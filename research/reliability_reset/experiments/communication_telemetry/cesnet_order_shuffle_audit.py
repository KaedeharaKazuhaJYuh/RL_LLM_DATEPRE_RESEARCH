"""Compare sealed normal/shuffled predictions against the same development labels."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from .cesnet_input import iter_batches
from .smoke_cesnet_cuda_models import EXPECTED, HERE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--runs-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    digest = hashlib.sha256()
    with args.archive.open('rb') as f:
        while block := f.read(8 * 1024 * 1024):
            digest.update(block)
    if digest.hexdigest() != EXPECTED:
        raise ValueError('archive hash mismatch')
    manifest = HERE / 'CESNET_TLS_YEAR22_XS_SPLIT_MANIFEST_2026_11_10.csv'
    if hashlib.sha256(manifest.read_bytes().replace(b'\r\n', b'\n')).hexdigest() != '9eb553e31354665e5d15b5b4b0f4f1f13bac0b252562c9350f772d0e0aa4f33d':
        raise ValueError('manifest hash mismatch')
    with manifest.open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    pairs = [
        ('seed1_ann', 'ann_gru', 'ann-epoch80-transfer-20261206', 'ann-seed1-shuffle-20261206', 'CESNET_ANN_EPOCH80_TRANSFER_2026_12_06.json', 'CESNET_ORDER_SHUFFLE_ANN_SEED1_2026_12_06.json'),
        ('seed1_snn', 'snn_lif_surrogate', 'snn-epoch80-transfer-20261121', 'snn-seed1-shuffle-20261206', 'CESNET_SNN_EPOCH80_TRANSFER_2026_11_21.json', 'CESNET_ORDER_SHUFFLE_SNN_SEED1_2026_12_06.json'),
        ('seed2_ann', 'ann_gru', 'ann-snn-epoch80-seed2-transfer-20261206', 'ann-snn-seed2-shuffle-20261206', 'CESNET_ANN_SNN_80_SEED2_TRANSFER_2026_12_06.json', 'CESNET_ORDER_SHUFFLE_SEED2_2026_12_06.json'),
        ('seed2_snn', 'snn_lif_surrogate', 'ann-snn-epoch80-seed2-transfer-20261206', 'ann-snn-seed2-shuffle-20261206', 'CESNET_ANN_SNN_80_SEED2_TRANSFER_2026_12_06.json', 'CESNET_ORDER_SHUFFLE_SEED2_2026_12_06.json'),
    ]
    result = {'dataset_sha256': EXPECTED, 'scope': 'same-row development diagnostics; shuffled tuples are out-of-distribution', 'pairs': {}}
    for week in (16, 17, 18):
        dates = [r['date'] for r in rows if r['iso_year']=='2022' and int(r['iso_week'])==week]
        labels, row_ids, date_ids = [], [], []
        for batch in iter_batches(args.archive, dates, include_labels=True):
            labels.append(batch.labels)
            row_ids.append(batch.row_indices)
            date_ids.extend(batch.dates)
        truth = np.concatenate(labels)
        expected_rows = np.concatenate(row_ids)
        expected_dates = np.asarray(date_ids)
        for key, model, normal_dir, shuffled_dir, normal_summary, shuffled_summary in pairs:
            normal = json.loads((HERE / normal_summary).read_text(encoding='utf-8'))
            shuffled = json.loads((HERE / shuffled_summary).read_text(encoding='utf-8'))
            if normal['models'][model]['checkpoint_sha256'] != shuffled['models'][model]['checkpoint_sha256']:
                raise ValueError('checkpoint mismatch')
            preds = []
            for directory, summary in ((normal_dir, normal), (shuffled_dir, shuffled)):
                path = args.runs_root / directory / f'{model}_w{week}_predictions.npz'
                if hashlib.sha256(path.read_bytes()).hexdigest() != summary['models'][model]['weeks'][str(week)]['score']['prediction_sha256']:
                    raise ValueError('prediction checksum mismatch')
                with np.load(path) as sealed:
                    if not np.array_equal(sealed['date'], expected_dates) or not np.array_equal(sealed['row'], expected_rows):
                        raise ValueError('prediction rows differ')
                    preds.append(sealed['prediction'])
            before, after = preds
            was_correct, now_correct = before == truth, after == truth
            result['pairs'].setdefault(key, {})[str(week)] = {'rows': len(truth),
                'prediction_changes': int((before != after).sum()),
                'correct_to_wrong': int((was_correct & ~now_correct).sum()),
                'wrong_to_correct': int((~was_correct & now_correct).sum()),
                'normal_correct': int(was_correct.sum()), 'shuffled_correct': int(now_correct.sum())}
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
