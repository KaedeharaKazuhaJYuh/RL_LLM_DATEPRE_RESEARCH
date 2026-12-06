"""Matched post-hoc prototype-readout diagnostic on frozen CESNET checkpoints."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import tables
import torch

from .cesnet_input import iter_batches
from .cesnet_prequential import run_week
from .smoke_cesnet_cuda_models import Ann, DeepSet, Snn

HERE = Path(__file__).parent
MODEL_TYPES = {
    'ann_gru': Ann,
    'snn_lif_surrogate': Snn,
    'deepset_mean': DeepSet,
}
RUN_NAMES = {
    'ann_gru': 'ann',
    'snn_lif_surrogate': 'snn',
    'deepset_mean': 'deepset',
}


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        while block := stream.read(8 * 1024 * 1024):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('data_root', type=Path, help='directory containing frozen checkpoints and W19-W42 baseline runs')
    parser.add_argument('output_root', type=Path, help='new directory outside the repository for prediction artifacts')
    parser.add_argument('summary_output', type=Path)
    args = parser.parse_args()
    if args.output_root.exists() or args.summary_output.exists():
        raise ValueError('output directory and summary path must both be new')

    lock_path = HERE / 'CESNET_TEMPORAL_BASELINE_W19_42_LOCK_2026_12_06.json'
    alignment_path = HERE / 'CESNET_TEMPORAL_BASELINE_W19_42_ALIGNMENT_2026_12_06.json'
    manifest_path = HERE / 'CESNET_TLS_YEAR22_XS_SPLIT_MANIFEST_2026_11_10.csv'
    design_path = HERE / 'CESNET_MATCHED_PROTOTYPE_READOUT_DESIGN_W19_42_2026_12_06.md'
    lock = json.loads(lock_path.read_text(encoding='utf-8'))
    alignment = json.loads(alignment_path.read_text(encoding='utf-8'))
    if sha256(args.archive) != lock['dataset_sha256']:
        raise ValueError('dataset checksum differs from frozen baseline')
    if hashlib.sha256(manifest_path.read_bytes().replace(b'\r\n', b'\n')).hexdigest() != lock['split_manifest_sha256']:
        raise ValueError('split manifest checksum differs from frozen baseline')
    if alignment['cross_model_row_alignment_all_exact'] is not True:
        raise ValueError('baseline alignment manifest does not certify exact cross-model row alignment')
    if not torch.cuda.is_available():
        raise RuntimeError('this audit requires the frozen baseline CUDA execution path')
    device = torch.device('cuda')

    with manifest_path.open(encoding='utf-8', newline='') as stream:
        split = list(csv.DictReader(stream))
    dates_by_week = {
        week: [row['date'] for row in split if row['iso_year'] == '2022' and int(row['iso_week']) == week]
        for week in (*range(11, 15), *range(19, 43))
    }
    training_summaries = {
        1: HERE / 'CESNET_SNN_EPOCH80_2026_11_16.json',
        2: HERE / 'CESNET_ANN_SNN_80_SEED2_2026_12_06.json',
    }
    label_seeds = {1: 20261112, 2: 20261206}
    args.output_root.mkdir(parents=True)
    results = {
        'status': 'matched post-hoc development diagnostic; not a contribution claim',
        'dataset_sha256': lock['dataset_sha256'],
        'split_manifest_sha256': lock['split_manifest_sha256'],
        'lock_sha256': sha256(lock_path),
        'baseline_alignment_sha256': sha256(alignment_path),
        'design_sha256': sha256(design_path),
        'script_sha256': sha256(Path(__file__)),
        'window': '2022 ISO W19-W42',
        'frozen_no_update': True,
        'readout': 'class mean of each frozen 32D head-input representation; L2-normalized cosine similarity',
        'same_4000_training_labels_per_seed_across_architectures': True,
        'w43_w51_metrics_opened': False,
        'seeds': {},
    }

    for seed in (1, 2):
        training_summary_path = training_summaries[seed]
        training_summary = json.loads(training_summary_path.read_text(encoding='utf-8'))
        rng = np.random.default_rng(label_seeds[seed])
        train_events, train_masks, train_labels, selected_refs = [], [], [], []
        with tables.open_file(args.archive, mode='r') as archive:
            populations = {
                week: sum(archive.get_node('/flows/D' + day.replace('-', '')).nrows
                          for day in dates_by_week[week])
                for week in range(11, 15)
            }
        for week in range(11, 15):
            chosen = np.sort(rng.choice(populations[week], size=1000, replace=False))
            offset = 0
            for batch in iter_batches(args.archive, dates_by_week[week], batch_size=4096, include_labels=True):
                positions = np.flatnonzero(np.isin(np.arange(offset, offset + len(batch.row_indices)), chosen))
                if positions.size:
                    train_events.append(batch.events[positions])
                    train_masks.append(batch.mask[positions])
                    train_labels.append(batch.labels[positions])
                    selected_refs.extend(f'{batch.dates[i]}:{int(batch.row_indices[i])}' for i in positions)
                offset += len(batch.row_indices)
            if offset != populations[week]:
                raise ValueError(f'seed {seed}, week {week}: training population changed')
        sample_row_hash = hashlib.sha256('\n'.join(selected_refs).encode()).hexdigest()
        if len(selected_refs) != 4000 or sample_row_hash != training_summary['sampled_row_ids_sha256']:
            raise ValueError(f'seed {seed}: reconstructed training rows differ from frozen training summary')
        train_events = np.concatenate(train_events)
        train_masks = np.concatenate(train_masks)
        train_labels = np.concatenate(train_labels).astype(np.int32)
        seed_result = {
            'training_summary_sha256': sha256(training_summary_path),
            'training_sample_row_sha256': sample_row_hash,
            'training_labels': len(train_labels),
            'architectures': {},
        }

        for model_name, constructor in MODEL_TYPES.items():
            checkpoint_info = lock['checkpoints'][f'seed{seed}'][model_name]
            checkpoint_path = args.data_root / checkpoint_info['checkpoint_relative_path']
            checkpoint_hash = sha256(checkpoint_path)
            if checkpoint_hash != checkpoint_info['checkpoint_sha256']:
                raise ValueError(f'seed {seed}, {model_name}: checkpoint differs from frozen lock')
            saved = torch.load(checkpoint_path, map_location='cpu', weights_only=True)
            classes = np.asarray(saved['classes'], dtype=np.int32)
            event_mean = torch.tensor(saved['event_mean'], device=device, dtype=torch.float32)
            event_scale = torch.tensor(saved['event_scale'], device=device, dtype=torch.float32)
            model = constructor(len(classes)).to(device)
            model.load_state_dict(saved['model'])
            model.eval()
            captured = []

            def capture_head_input(module, inputs):
                captured.append(inputs[0].detach())

            hook = model.head.register_forward_pre_hook(capture_head_input)

            def forward(events, masks):
                values = torch.as_tensor(events, device=device, dtype=torch.float32)
                values = torch.sign(values) * torch.log1p(torch.abs(values))
                mask_tensor = torch.as_tensor(masks, device=device)
                values = ((values - event_mean) / event_scale) * mask_tensor.unsqueeze(-1)
                captured.clear()
                with torch.inference_mode():
                    logits = model(values, mask_tensor)
                return logits.cpu().numpy(), captured.pop().cpu().numpy()

            training_features = []
            for start in range(0, 4000, 256):
                _, features = forward(train_events[start:start + 256], train_masks[start:start + 256])
                training_features.append(features)
            training_features = np.concatenate(training_features)
            prototype_codes = np.unique(train_labels)
            prototypes = np.stack([
                training_features[train_labels == code].mean(axis=0) for code in prototype_codes
            ])
            prototypes /= np.maximum(np.linalg.norm(prototypes, axis=1, keepdims=True), 1e-12)

            run_name = RUN_NAMES[model_name]
            baseline_root = args.data_root / f'w19-42-seed{seed}-{run_name}-20261206'
            baseline_summary_path = baseline_root / 'summary.json'
            if sha256(baseline_summary_path) != alignment['run_summary_sha256'][f'seed{seed}_{run_name}']:
                raise ValueError(f'seed {seed}, {model_name}: baseline summary differs from frozen alignment manifest')
            baseline_summary = json.loads(baseline_summary_path.read_text(encoding='utf-8'))
            metric_model_key = model_name
            if metric_model_key not in baseline_summary['models']:
                raise ValueError(f'{baseline_summary_path}: missing model {metric_model_key}')
            run_output = args.output_root / f'w19-42-seed{seed}-{run_name}-prototype-20261206'
            run_output.mkdir()
            weekly = {}
            for week in range(19, 43):
                prediction_path = run_output / f'prototype_w{week}_predictions.npz'
                linear_predictions = []

                def predict(batch):
                    logits, features = forward(batch.events, batch.mask)
                    linear_predictions.append(classes[logits.argmax(axis=1)])
                    features /= np.maximum(np.linalg.norm(features, axis=1, keepdims=True), 1e-12)
                    return prototype_codes[(features @ prototypes.T).argmax(axis=1)]

                score, released = run_week(args.archive, dates_by_week[week], predict, classes, 1000,
                                           20261114 + week, prediction_path, batch_size=2048)
                baseline_path = baseline_root / f'{metric_model_key}_w{week}_predictions.npz'
                baseline_metric = baseline_summary['models'][metric_model_key]['weeks'][str(week)]['score']
                if sha256(baseline_path) != baseline_metric['prediction_sha256']:
                    raise ValueError(f'seed {seed}, {model_name}, week {week}: baseline prediction hash mismatch')
                linear_predictions = np.concatenate(linear_predictions)
                with np.load(baseline_path, allow_pickle=False) as baseline, np.load(prediction_path, allow_pickle=False) as proto:
                    if not np.array_equal(baseline['date'], proto['date']) or not np.array_equal(baseline['row'], proto['row']):
                        raise ValueError(f'seed {seed}, {model_name}, week {week}: prediction rows are not aligned')
                    if not np.array_equal(linear_predictions, baseline['prediction']):
                        raise ValueError(f'seed {seed}, {model_name}, week {week}: frozen linear predictions do not reproduce')
                    predicted_classes = int(len(np.unique(proto['prediction'])))
                if score['flows'] != baseline_metric['flows']:
                    raise ValueError(f'seed {seed}, {model_name}, week {week}: flow count differs from baseline')
                weekly[str(week)] = {
                    'flows': score['flows'],
                    'linear_macro_f1': baseline_metric['macro_f1_fixed_vocabulary'],
                    'prototype_macro_f1': score['macro_f1_fixed_vocabulary'],
                    'macro_f1_delta': score['macro_f1_fixed_vocabulary'] - baseline_metric['macro_f1_fixed_vocabulary'],
                    'linear_accuracy': baseline_metric['accuracy'],
                    'prototype_accuracy': score['accuracy'],
                    'linear_predicted_classes': baseline_summary['models'][metric_model_key]['weeks'][str(week)]['predicted_classes'],
                    'prototype_predicted_classes': predicted_classes,
                    'prototype_prediction_sha256': sha256(prediction_path),
                    'released_labels': len(released),
                }
            hook.remove()
            weekly_rows = list(weekly.values())
            mean_f1_delta = float(np.mean([item['macro_f1_delta'] for item in weekly_rows]))
            mean_linear_predicted = float(np.mean([item['linear_predicted_classes'] for item in weekly_rows]))
            mean_prototype_predicted = float(np.mean([item['prototype_predicted_classes'] for item in weekly_rows]))
            seed_result['architectures'][model_name] = {
                'checkpoint_sha256': checkpoint_hash,
                'classes_seen': int(len(prototype_codes)),
                'classes_absent_from_training': int(len(classes) - len(prototype_codes)),
                'mean_weekly_linear_macro_f1': float(np.mean([item['linear_macro_f1'] for item in weekly_rows])),
                'mean_weekly_prototype_macro_f1': float(np.mean([item['prototype_macro_f1'] for item in weekly_rows])),
                'mean_weekly_macro_f1_delta': mean_f1_delta,
                'positive_macro_f1_weeks': int(sum(item['macro_f1_delta'] > 0 for item in weekly_rows)),
                'mean_weekly_linear_accuracy': float(np.mean([item['linear_accuracy'] for item in weekly_rows])),
                'mean_weekly_prototype_accuracy': float(np.mean([item['prototype_accuracy'] for item in weekly_rows])),
                'mean_weekly_linear_predicted_classes': mean_linear_predicted,
                'mean_weekly_prototype_predicted_classes': mean_prototype_predicted,
                'prototype_predictions_all_hashed': True,
                'weekly': weekly,
            }
        seed_result['snn_minus_deepset_prototype_macro_f1'] = (
            seed_result['architectures']['snn_lif_surrogate']['mean_weekly_prototype_macro_f1'] -
            seed_result['architectures']['deepset_mean']['mean_weekly_prototype_macro_f1']
        )
        seed_result['snn_minus_deepset_prototype_accuracy'] = (
            seed_result['architectures']['snn_lif_surrogate']['mean_weekly_prototype_accuracy'] -
            seed_result['architectures']['deepset_mean']['mean_weekly_prototype_accuracy']
        )
        results['seeds'][str(seed)] = seed_result

    gate = all(
        item['snn_minus_deepset_prototype_macro_f1'] >= 0.010 and
        item['snn_minus_deepset_prototype_accuracy'] >= -0.010
        for item in results['seeds'].values()
    )
    results['diagnostic_gate_pass'] = bool(gate)
    results['interpretation'] = (
        'SNN-specific readout signal under this prototype rule; not a contribution or significance claim'
        if gate else 'No SNN-specific advantage demonstrated under this matched prototype rule'
    )
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    args.summary_output.write_text(json.dumps(results, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps({
        'diagnostic_gate_pass': results['diagnostic_gate_pass'],
        'seeds': {
            seed: {
                'snn_minus_deepset_prototype_macro_f1': item['snn_minus_deepset_prototype_macro_f1'],
                'snn_minus_deepset_prototype_accuracy': item['snn_minus_deepset_prototype_accuracy'],
                'models': {
                    name: {key: model[key] for key in (
                        'mean_weekly_prototype_macro_f1', 'mean_weekly_prototype_accuracy',
                        'mean_weekly_linear_macro_f1', 'mean_weekly_linear_accuracy',
                        'mean_weekly_prototype_predicted_classes',
                    )}
                    for name, model in item['architectures'].items()
                },
            }
            for seed, item in results['seeds'].items()
        },
    }, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
