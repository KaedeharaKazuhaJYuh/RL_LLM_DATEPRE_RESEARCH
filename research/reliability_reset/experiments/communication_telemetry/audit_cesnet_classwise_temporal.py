"""Explain the frozen W19-W42 SNN versus Deep Sets macro-F1 gap by class."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
import tables

HERE = Path(__file__).parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('run_root', type=Path, help='directory containing the six frozen w19-42 run folders')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()

    manifest = HERE / 'CESNET_TLS_YEAR22_XS_SPLIT_MANIFEST_2026_11_10.csv'
    lock_path = HERE / 'CESNET_TEMPORAL_BASELINE_W19_42_LOCK_2026_12_06.json'
    alignment_path = HERE / 'CESNET_TEMPORAL_BASELINE_W19_42_ALIGNMENT_2026_12_06.json'
    lock = json.loads(lock_path.read_text(encoding='utf-8'))
    alignment = json.loads(alignment_path.read_text(encoding='utf-8'))
    digest = hashlib.sha256()
    with args.archive.open('rb') as stream:
        while block := stream.read(8 * 1024 * 1024):
            digest.update(block)
    if digest.hexdigest() != lock['dataset_sha256']:
        raise ValueError('dataset checksum differs from frozen W19-W42 baseline')
    if hashlib.sha256(manifest.read_bytes().replace(b'\r\n', b'\n')).hexdigest() != lock['split_manifest_sha256']:
        raise ValueError('split manifest checksum differs from frozen W19-W42 baseline')
    with manifest.open(encoding='utf-8', newline='') as stream:
        split = list(csv.DictReader(stream))
    dates_by_week = {
        week: [row['date'] for row in split
               if row['iso_year'] == '2022' and int(row['iso_week']) == week]
        for week in (*range(11, 15), *range(19, 43))
    }
    dates = sorted({day for week_dates in dates_by_week.values() for day in week_dates})
    labels_by_date = {}
    with tables.open_file(args.archive, mode='r') as archive:
        for day in dates:
            labels_by_date[day] = archive.get_node('/flows/D' + day.replace('-', '')).col('APP').astype(np.int32)

    training_summaries = {
        1: HERE / 'CESNET_DEEPSET_SEED1_2026_12_06.json',
        2: HERE / 'CESNET_ANN_SNN_80_SEED2_2026_12_06.json',
    }
    label_seeds = {1: 20261112, 2: 20261206}
    training_support = {}
    for seed in (1, 2):
        summary = json.loads(training_summaries[seed].read_text(encoding='utf-8'))
        rng = np.random.default_rng(label_seeds[seed])
        support = Counter()
        selected_refs = []
        for week in range(11, 15):
            week_dates = dates_by_week[week]
            population = sum(len(labels_by_date[day]) for day in week_dates)
            chosen = np.sort(rng.choice(population, size=1000, replace=False))
            offset = 0
            for day in week_dates:
                day_labels = labels_by_date[day]
                selected = chosen[(chosen >= offset) & (chosen < offset + len(day_labels))] - offset
                selected_refs.extend(f'{day}:{int(row)}' for row in selected)
                support.update(map(int, day_labels[selected]))
                offset += len(day_labels)
        row_hash = hashlib.sha256('\n'.join(selected_refs).encode()).hexdigest()
        if row_hash != summary['sampled_row_ids_sha256'] or len(selected_refs) != 4000:
            raise ValueError(f'seed {seed}: reconstructed training sample differs from frozen summary')
        training_support[seed] = support

    classes = np.unique(np.concatenate([labels_by_date[day]
                                        for week in range(11, 15)
                                        for day in dates_by_week[week]]))
    if len(classes) != 180:
        raise ValueError(f'expected the frozen 180-class vocabulary, found {len(classes)}')

    model_names = {'ann': 'ann_gru', 'snn': 'snn_lif_surrogate', 'deepset': 'deepset_mean'}
    metrics = {}
    alignments = 0
    training_summary_hashes = {}
    for seed in (1, 2):
        training_summary_hashes[str(seed)] = hashlib.sha256(training_summaries[seed].read_bytes()).hexdigest()
        run_summaries = {}
        for short, model_name in model_names.items():
            summary_path = args.run_root / f'w19-42-seed{seed}-{short}-20261206' / 'summary.json'
            summary_hash = hashlib.sha256(summary_path.read_bytes()).hexdigest()
            if summary_hash != alignment['run_summary_sha256'][f'seed{seed}_{short}']:
                raise ValueError(f'{summary_path}: run summary differs from frozen alignment manifest')
            run_summaries[short] = json.loads(summary_path.read_text(encoding='utf-8'))
        confusion = {short: np.zeros((len(classes), len(classes)), dtype=np.int64)
                     for short in model_names}
        weekly_confusion = {short: [] for short in model_names}
        weekly_predicted_classes = {short: [] for short in model_names}
        weekly_macro_f1 = {short: [] for short in model_names}
        weekly_accuracy = {short: [] for short in model_names}
        for week in range(19, 43):
            sealed = {}
            for short, model_name in model_names.items():
                run_dir = args.run_root / f'w19-42-seed{seed}-{short}-20261206'
                run_summary = run_summaries[short]
                prediction_path = run_dir / f'{model_name}_w{week}_predictions.npz'
                expected_hash = run_summary['models'][model_name]['weeks'][str(week)]['score']['prediction_sha256']
                if hashlib.sha256(prediction_path.read_bytes()).hexdigest() != expected_hash:
                    raise ValueError(f'{prediction_path}: prediction hash differs from run summary')
                with np.load(prediction_path, allow_pickle=False) as saved:
                    sealed[short] = (saved['date'].copy(), saved['row'].copy(), saved['prediction'].copy())
            ref_date, ref_row, _ = sealed['ann']
            if any(not np.array_equal(ref_date, sealed[name][0]) or
                   not np.array_equal(ref_row, sealed[name][1]) for name in model_names):
                raise ValueError(f'seed {seed}, week {week}: model rows are not exactly aligned')
            alignments += 1
            y_true = np.empty(len(ref_row), dtype=np.int32)
            for day in np.unique(ref_date):
                day = str(day)
                selected = ref_date == day
                y_true[selected] = labels_by_date[day][ref_row[selected]]
            true_index = np.searchsorted(classes, y_true)
            if not np.array_equal(classes[true_index], y_true):
                raise ValueError(f'seed {seed}, week {week}: evaluation label outside fixed vocabulary')
            for short in model_names:
                y_pred = sealed[short][2]
                pred_index = np.searchsorted(classes, y_pred)
                if not np.array_equal(classes[pred_index], y_pred):
                    raise ValueError(f'seed {seed}, week {week}: prediction outside fixed vocabulary')
                cm = np.bincount(true_index * len(classes) + pred_index,
                                 minlength=len(classes) ** 2).reshape(len(classes), len(classes))
                confusion[short] += cm
                weekly_confusion[short].append(cm)
                weekly_predicted_classes[short].append(int(np.count_nonzero(cm.sum(axis=0))))
                tp = np.diag(cm)
                denominator = 2 * tp + cm.sum(axis=0) - tp + cm.sum(axis=1) - tp
                f1 = np.divide(2 * tp, denominator, out=np.zeros_like(tp, dtype=float), where=denominator > 0)
                weekly_macro_f1[short].append(float(f1.mean()))
                weekly_accuracy[short].append(float(tp.sum() / cm.sum()))
                frozen_score = run_summaries[short]['models'][model_names[short]]['weeks'][str(week)]['score']
                if abs(weekly_macro_f1[short][-1] - frozen_score['macro_f1_fixed_vocabulary']) > 1e-12:
                    raise ValueError(f'seed {seed}, week {week}, {short}: macro-F1 does not reproduce')
                if abs(weekly_accuracy[short][-1] - frozen_score['accuracy']) > 1e-12:
                    raise ValueError(f'seed {seed}, week {week}, {short}: accuracy does not reproduce')

        seed_result = {}
        total_flows = int(confusion['ann'].sum())
        eval_support = confusion['ann'].sum(axis=1)
        for short in model_names:
            cm = confusion[short]
            tp = np.diag(cm)
            predicted_support = cm.sum(axis=0)
            pooled_recall = np.divide(tp, eval_support, out=np.full(len(classes), np.nan), where=eval_support > 0)
            pooled_precision = np.divide(tp, predicted_support, out=np.full(len(classes), np.nan), where=predicted_support > 0)
            per_class = []
            for index, code in enumerate(classes):
                recalls = []
                weeks_present = 0
                for week_cm in weekly_confusion[short]:
                    week_support = int(week_cm[index].sum())
                    if week_support:
                        weeks_present += 1
                        recalls.append(float(week_cm[index, index] / week_support))
                precision = None if np.isnan(pooled_precision[index]) else float(pooled_precision[index])
                recall = None if np.isnan(pooled_recall[index]) else float(pooled_recall[index])
                f1 = 0.0 if precision is None or recall is None or precision + recall == 0 else 2 * precision * recall / (precision + recall)
                per_class.append({
                    'app_code': int(code),
                    'training_label_support': int(training_support[seed][int(code)]),
                    'w19_w42_true_support': int(eval_support[index]),
                    'w19_w42_predicted_support': int(predicted_support[index]),
                    'weeks_with_true_support': weeks_present,
                    'mean_weekly_recall': None if not recalls else float(np.mean(recalls)),
                    'pooled_recall': recall,
                    'pooled_precision': precision,
                    'pooled_f1': f1,
                })
            seed_result[short] = {
                'mean_weekly_macro_f1': float(np.mean(weekly_macro_f1[short])),
                'mean_weekly_accuracy': float(np.mean(weekly_accuracy[short])),
                'mean_weekly_predicted_class_count': float(np.mean(weekly_predicted_classes[short])),
                'pooled_macro_recall': float(np.nanmean(pooled_recall)),
                'classes_predicted_at_least_once': int(np.count_nonzero(predicted_support)),
                'evaluation_rows': total_flows,
                'per_class': per_class,
            }
        per_class_by_code = {short: {row['app_code']: row for row in seed_result[short]['per_class']}
                             for short in model_names}
        unseen_training_codes = [int(code) for code in classes
                                 if training_support[seed].get(int(code), 0) == 0]
        unseen_evaluation_flows = int(sum(eval_support[np.searchsorted(classes, code)]
                                          for code in unseen_training_codes))
        for short in model_names:
            seen_recall = [row['pooled_recall'] for row in seed_result[short]['per_class']
                           if row['training_label_support'] > 0 and row['pooled_recall'] is not None]
            seed_result[short]['pooled_macro_recall_on_training_seen_classes'] = float(np.mean(seen_recall))
            seed_result[short]['unseen_training_classes_predicted'] = sum(
                row['training_label_support'] == 0 and row['w19_w42_predicted_support'] > 0
                for row in seed_result[short]['per_class'])
        deltas = []
        both_zero = 0
        for code in map(int, classes):
            recall_snn = per_class_by_code['snn'][code]['mean_weekly_recall']
            recall_set = per_class_by_code['deepset'][code]['mean_weekly_recall']
            if recall_snn is not None and recall_set is not None:
                deltas.append((recall_set - recall_snn, code))
                both_zero += recall_snn == 0 and recall_set == 0
        seed_result['class_recall_comparison'] = {
            'metric': 'mean weekly recall over weeks with true class support',
            'deep_sets_recall_advantage_classes': sum(value > 0 for value, _ in deltas),
            'snn_recall_advantage_classes': sum(value < 0 for value, _ in deltas),
            'tied_classes': sum(value == 0 for value, _ in deltas),
            'both_zero_recall_classes': int(both_zero),
            'largest_deep_sets_advantages': [
                {'app_code': code, 'deep_sets_minus_snn_mean_weekly_recall': value,
                 'training_label_support': int(training_support[seed][code]),
                 'w19_w42_true_support': int(per_class_by_code['snn'][code]['w19_w42_true_support'])}
                for value, code in sorted(deltas, reverse=True)[:10]
            ],
            'largest_snn_advantages': [
                {'app_code': code, 'deep_sets_minus_snn_mean_weekly_recall': value,
                 'training_label_support': int(training_support[seed][code]),
                 'w19_w42_true_support': int(per_class_by_code['snn'][code]['w19_w42_true_support'])}
                for value, code in sorted(deltas)[:10]
            ],
        }
        metrics[str(seed)] = {
            'training_label_support': {str(int(code)): int(training_support[seed][int(code)]) for code in classes},
            'training_classes_seen': int(sum(training_support[seed].get(int(code), 0) > 0 for code in classes)),
            'training_classes_unseen': int(sum(training_support[seed].get(int(code), 0) == 0 for code in classes)),
            'unseen_training_classes_evaluation_flows': unseen_evaluation_flows,
            'unseen_training_classes_evaluation_flow_fraction': float(unseen_evaluation_flows / total_flows),
            'total_evaluation_flows': total_flows,
            'models': seed_result,
        }

    output = {
        'status': 'posthoc development diagnosis; not a new mechanism test',
        'dataset_sha256': lock['dataset_sha256'],
        'split_manifest_sha256': lock['split_manifest_sha256'],
        'frozen_alignment_manifest_sha256': hashlib.sha256(alignment_path.read_bytes()).hexdigest(),
        'analysis_script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'training_summary_sha256': training_summary_hashes,
        'window': '2022 ISO W19-W42',
        'fixed_class_count': int(len(classes)),
        'evaluation_weekly_rows_reproduced': alignments,
        'w43_w51_metrics_opened': False,
        'training_support_reconstructed_and_hash_matched': True,
        'pooled_per_class_metrics_are_descriptive': True,
        'seeds': metrics,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps({
        seed: {
            'training_classes_seen': result['training_classes_seen'],
            'training_classes_unseen': result['training_classes_unseen'],
            'unseen_training_class_evaluation_flow_fraction': result['unseen_training_classes_evaluation_flow_fraction'],
            'models': {name: {
                'mean_weekly_macro_f1': model['mean_weekly_macro_f1'],
                'mean_weekly_predicted_class_count': model['mean_weekly_predicted_class_count'],
                'classes_predicted_at_least_once': model['classes_predicted_at_least_once'],
                'pooled_macro_recall_on_training_seen_classes': model['pooled_macro_recall_on_training_seen_classes'],
            } for name, model in result['models'].items() if name in model_names},
            'class_recall_comparison': {
                key: result['models']['class_recall_comparison'][key]
                for key in ('deep_sets_recall_advantage_classes','snn_recall_advantage_classes',
                            'tied_classes','both_zero_recall_classes')
            },
        } for seed, result in metrics.items()
    }, indent=2))


if __name__ == '__main__':
    main()
