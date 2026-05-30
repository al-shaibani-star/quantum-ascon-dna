"""Re-run all experiments needed for the IJIES revision and dump JSON.

Outputs to: INASS/revised_experiments.json
Sections produced:
    table1_text_metrics       (9 text sizes, QAD mode)
    table2_text_comparison    (QAD vs Standard for selected sizes)
    table5_image_metrics      (3 image sizes, QAD mode)
    table_image_differential  (renamed from duplicate Table 5)
    table3_avalanche          (key & plaintext)
    table4_key_sensitivity    (5 perturbation magnitudes)
    table6_nist               (frequency, runs, serial-corr, block-entropy)
    table_param_sensitivity   (6 chaotic-regime configs)
    table_performance         (timing for several sizes, QAD vs Std)
"""
import json
import os
import time
import numpy as np
from PIL import Image

import quantum_ascon_core as qac

# Reproducibility
SEED = 0xA5C0
rng = np.random.default_rng(SEED)

# Fixed parameters used throughout the experiments
ALPHA, BETA = 3.78, 0.15
X0, Y0, Z0 = 0.45, 0.12, 0.13
NUM_STEPS = 10000
USER_KEY = "ijies-revision-2026-05"


def metrics_pair(plaintext_bytes, ct_bytes):
    A = list(plaintext_bytes)
    B = [int(v) % 256 for v in ct_bytes]
    n = min(len(A), len(B))
    return qac.calc_all_metrics(A[:n], B[:n])


# -----------------------------------------------------------------
# Table 1: Text encryption metrics across 9 sizes (QAD mode)
# Sizes mirror the original Table 1: 47, 100, 250, 500, 558, 1000, 2000, 5000, 10000
# -----------------------------------------------------------------
text_sizes = [47, 100, 250, 500, 558, 1000, 2000, 5000, 10000]
table1 = []
for sz in text_sizes:
    # Deterministic test plaintext for reproducibility (printable ASCII)
    pt_bytes = bytes(rng.integers(33, 127, size=sz, dtype=np.uint8))
    pt_str = pt_bytes.decode('ascii')

    t0 = time.time_ns()
    enc = qac.encrypt_text(pt_str, USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_dna')
    elapsed = (time.time_ns() - t0) / 1e9

    m = metrics_pair(pt_bytes, enc['ciphertext'])
    row = {
        'Size (B)': sz,
        'NPCR': round(m['NPCR'], 4),
        'UACI': round(m['UACI'], 4),
        'Entropy (Orig.)': round(m['Shannon Entropy [Original]'], 4),
        'Entropy (Enc.)': round(m['Shannon Entropy [Encrypted]'], 4),
        'Correlation': round(m['Correlation Coefficient'], 4),
        'MSE': round(m['Mean Squared Error'], 2),
        'Hamming (bits/byte)': round(m['Hamming Distance'], 4),
        'EQ': round(m['Encryption Quality'], 4),
        'Time (s)': round(elapsed, 6),
    }
    table1.append(row)
    print(f"[Table1] {sz:5d}B  NPCR={row['NPCR']}  Entropy={row['Entropy (Enc.)']}  Corr={row['Correlation']}")


# -----------------------------------------------------------------
# Table 2: QAD vs Standard mode text comparison
# -----------------------------------------------------------------
table2 = []
comp_sizes = [100, 500, 1000, 2000, 5000, 10000]
for sz in comp_sizes:
    pt_bytes = bytes(rng.integers(33, 127, size=sz, dtype=np.uint8))
    pt_str = pt_bytes.decode('ascii')

    qad = qac.encrypt_text(pt_str, USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_dna')
    std = qac.encrypt_text(pt_str, USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_standard')

    mq = metrics_pair(pt_bytes, qad['ciphertext'])
    ms = metrics_pair(pt_bytes, std['ciphertext'])
    table2.append({
        'Size (B)': sz,
        'NPCR (QAD)': round(mq['NPCR'], 4),
        'NPCR (Std)': round(ms['NPCR'], 4),
        'Entropy (QAD)': round(mq['Shannon Entropy [Encrypted]'], 4),
        'Entropy (Std)': round(ms['Shannon Entropy [Encrypted]'], 4),
    })


# -----------------------------------------------------------------
# Table 5: Image encryption metrics (3 sizes, QAD mode)
# -----------------------------------------------------------------
table5_img = []
for hw in [64, 128, 256]:
    # Synthetic but deterministic image (gradients with noise)
    img = np.zeros((hw, hw, 3), dtype=np.uint8)
    for i in range(hw):
        for j in range(hw):
            img[i, j, 0] = (i * 255 // (hw - 1)) & 0xFF
            img[i, j, 1] = (j * 255 // (hw - 1)) & 0xFF
            img[i, j, 2] = ((i + j) * 255 // (2 * (hw - 1))) & 0xFF
    img = (img.astype(np.int32) + rng.integers(-32, 33, size=img.shape)).clip(0, 255).astype(np.uint8)

    t0 = time.time_ns()
    enc = qac.encrypt_image(img, USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_dna')
    elapsed = (time.time_ns() - t0) / 1e9

    # Build the encrypted-image array (per app.py logic)
    enc_pixels = list(enc['ciphertext'])[4:]  # skip header
    total_px = enc['h'] * enc['w'] * 3
    enc_pixels = enc_pixels[:total_px]
    enc_img = np.array([v % 256 for v in enc_pixels], dtype=np.uint8).reshape((enc['h'], enc['w'], 3))

    im = qac.calc_image_metrics(img, enc_img)
    row = {
        'Size': f'{hw}x{hw}',
        'NPCR': round(im.get('NPCR', 0), 4),
        'UACI': round(im.get('UACI', 0), 4),
        'Entropy (Enc.)': round(im.get('Shannon Entropy [Encrypted]', 0), 4),
        'Correlation': round(im.get('Correlation Coefficient', 0), 4),
        'MSE': round(im.get('Mean Squared Error', 0), 2),
        'EQ': round(im.get('Encryption Quality', 0), 2),
        'PSNR (dB)': round(im.get('PSNR (dB)', 0), 4),
        'SSIM': round(im.get('SSIM', 0), 4),
        'Time (s)': round(elapsed, 4),
    }
    table5_img.append(row)
    print(f"[Table5img] {hw}x{hw}  NPCR={row['NPCR']}  Entropy={row['Entropy (Enc.)']}")


# -----------------------------------------------------------------
# Table 5 (duplicate -- to be renumbered): Differential attack on text
# -----------------------------------------------------------------
diff_pt = bytes(rng.integers(33, 127, size=1000, dtype=np.uint8)).decode('ascii')
diff_res = qac.differential_attack_resistance(diff_pt, USER_KEY, ALPHA, BETA,
                                              X0, Y0, Z0, NUM_STEPS,
                                              method='ascon_dna', is_image=False, num_tests=10)
diff_res_std = qac.differential_attack_resistance(diff_pt, USER_KEY, ALPHA, BETA,
                                                  X0, Y0, Z0, NUM_STEPS,
                                                  method='ascon_standard', is_image=False, num_tests=10)
table_diff = {
    'QAD': {
        'Avg NPCR': diff_res['Avg NPCR (Differential)'],
        'Avg UACI': diff_res['Avg UACI (Differential)'],
        'Avg Hamming (bits/byte)': round(diff_res['Avg Hamming (Differential)'], 4),
    },
    'Standard': {
        'Avg NPCR': diff_res_std['Avg NPCR (Differential)'],
        'Avg UACI': diff_res_std['Avg UACI (Differential)'],
        'Avg Hamming (bits/byte)': round(diff_res_std['Avg Hamming (Differential)'], 4),
    },
}


# -----------------------------------------------------------------
# Table 3: Avalanche effect (key and plaintext modes)
# -----------------------------------------------------------------
ava = qac.avalanche_effect_test(USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS,
                                method='ascon_dna', plaintext_size=256, trials=128)
table3 = {
    'Key Avalanche (%)': ava['Key Avalanche (%)'],
    'Key Avg Bits Changed': ava['Key Avg Bits Changed'],
    'Key Min Bits Changed': ava['Key Min Bits Changed'],
    'Key Max Bits Changed': ava['Key Max Bits Changed'],
    'PT Avalanche (%)': ava['PT Avalanche (%)'],
    'PT Avg Bits Changed': ava['PT Avg Bits Changed'],
    'PT Min Bits Changed': ava['PT Min Bits Changed'],
    'PT Max Bits Changed': ava['PT Max Bits Changed'],
    'Output Bit Length': ava['Output Bit Length'],
    'Plaintext Size (B)': ava['Plaintext Size (B)'],
    'Trials': ava['Trials'],
}


# -----------------------------------------------------------------
# Table 4: Key sensitivity (5 perturbation magnitudes)
# -----------------------------------------------------------------
ks_pt = bytes(rng.integers(33, 127, size=1000, dtype=np.uint8)).decode('ascii')
ks = qac.key_sensitivity_analysis(ks_pt, USER_KEY, ALPHA, BETA, X0, Y0, Z0,
                                  NUM_STEPS, method='ascon_dna', is_image=False, num_tests=5)
table4 = {
    'details': [
        {
            'perturbation': d['test'],
            'NPCR': round(d['npcr'], 4),
            'UACI': round(d['uaci'], 4),
            'Hamming (bits/byte)': round(d['hamming'], 4),
        }
        for d in ks['details']
    ],
    'avg': {
        'NPCR': ks['Avg NPCR (Key Sensitivity)'],
        'UACI': ks['Avg UACI (Key Sensitivity)'],
        'Hamming (bits/byte)': round(ks['Avg Hamming (Key Sensitivity)'], 4),
    },
}


# -----------------------------------------------------------------
# Table 6: NIST randomness analysis on the QAD ciphertext of 10kB text
# -----------------------------------------------------------------
pt_10k = bytes(rng.integers(33, 127, size=10000, dtype=np.uint8)).decode('ascii')
enc_10k = qac.encrypt_text(pt_10k, USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_dna')
ct_bytes = bytes(enc_10k['ciphertext'])

freq = qac.frequency_test(ct_bytes)
runs = qac.runs_test(ct_bytes)
serial = {
    'lag=1': round(qac.serial_correlation_test(ct_bytes, lag=1).get('Serial Correlation (lag=1)', 0), 4),
    'lag=2': round(qac.serial_correlation_test(ct_bytes, lag=2).get('Serial Correlation (lag=2)', 0), 4),
    'lag=5': round(qac.serial_correlation_test(ct_bytes, lag=5).get('Serial Correlation (lag=5)', 0), 4),
    'lag=10': round(qac.serial_correlation_test(ct_bytes, lag=10).get('Serial Correlation (lag=10)', 0), 4),
}
block_ent = {
    'bs=8':  round(qac.information_entropy_per_block(ct_bytes, 8).get('Avg Block Entropy', 0), 4),
    'bs=16': round(qac.information_entropy_per_block(ct_bytes, 16).get('Avg Block Entropy', 0), 4),
    'bs=32': round(qac.information_entropy_per_block(ct_bytes, 32).get('Avg Block Entropy', 0), 4),
}

# Known-plaintext uniqueness
kpt = qac.known_plaintext_resistance(USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_dna')

table6 = {
    'Frequency p-value': round(freq.get('p_value', 0), 4),
    'Frequency result': freq.get('result', '?'),
    'Runs p-value': round(runs.get('p_value', 0), 4),
    'Runs result': runs.get('result', '?'),
    'Serial Correlation': serial,
    'Block Entropy': block_ent,
    'Known-PT Unique': f"{kpt.get('Unique Ciphertext Blocks', 0)}/{kpt.get('Total Identical Plaintext Blocks', 0)}",
    'Known-PT Ratio': round(kpt.get('Uniqueness Ratio', 0), 4),
}


# -----------------------------------------------------------------
# Parameter sensitivity sweep (6 configs across the chaotic regime)
# -----------------------------------------------------------------
configs = [
    (3.60, 0.10, 0.30),
    (3.70, 0.12, 0.40),
    (3.78, 0.15, 0.45),
    (3.85, 0.20, 0.50),
    (3.95, 0.30, 0.60),
    (4.00, 0.45, 0.70),
]
param_pt = bytes(rng.integers(33, 127, size=2000, dtype=np.uint8)).decode('ascii')
param_pt_bytes = param_pt.encode('utf-8')

param_rows = []
for a, b, x in configs:
    enc = qac.encrypt_text(param_pt, USER_KEY, a, b, x, Y0, Z0, NUM_STEPS, 'ascon_dna')
    m = metrics_pair(param_pt_bytes, enc['ciphertext'])
    param_rows.append({
        'alpha': a, 'beta': b, 'x0': x,
        'NPCR': round(m['NPCR'], 4),
        'Entropy': round(m['Shannon Entropy [Encrypted]'], 4),
        'MSE': round(m['Mean Squared Error'], 0),
    })

npcr_arr = np.array([r['NPCR'] for r in param_rows])
ent_arr = np.array([r['Entropy'] for r in param_rows])
mse_arr = np.array([r['MSE'] for r in param_rows])
param_summary = {
    'NPCR mean': round(float(npcr_arr.mean()), 4),
    'NPCR std':  round(float(npcr_arr.std(ddof=0)), 6),
    'NPCR range': round(float(npcr_arr.max() - npcr_arr.min()), 4),
    'Entropy mean': round(float(ent_arr.mean()), 4),
    'Entropy std':  round(float(ent_arr.std(ddof=0)), 6),
    'Entropy range': round(float(ent_arr.max() - ent_arr.min()), 4),
    'MSE mean': round(float(mse_arr.mean()), 0),
    'MSE std':  round(float(mse_arr.std(ddof=0)), 0),
}
table_param = {'rows': param_rows, 'summary': param_summary}


# -----------------------------------------------------------------
# Performance overhead: QAD vs Standard timing across sizes
# -----------------------------------------------------------------
perf_rows = []
for sz in [100, 500, 1000, 2000, 5000, 10000]:
    pt = bytes(rng.integers(33, 127, size=sz, dtype=np.uint8)).decode('ascii')

    # Average several runs to reduce noise
    runs_n = 5
    qad_times = []
    std_times = []
    for _ in range(runs_n):
        t0 = time.time_ns()
        qac.encrypt_text(pt, USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_dna')
        qad_times.append((time.time_ns() - t0) / 1e9)
        t0 = time.time_ns()
        qac.encrypt_text(pt, USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_standard')
        std_times.append((time.time_ns() - t0) / 1e9)

    qad_t = float(np.median(qad_times))
    std_t = float(np.median(std_times))
    # Overhead defined as (QAD - Std) / Std  -- explicit denominator
    overhead = ((qad_t - std_t) / std_t) * 100 if std_t > 0 else 0
    perf_rows.append({
        'Size (B)': sz,
        'QAD time (s)': round(qad_t, 6),
        'Std time (s)': round(std_t, 6),
        'Overhead (%)': round(overhead, 2),
    })

out = {
    'meta': {
        'seed': SEED,
        'params': {'alpha': ALPHA, 'beta': BETA, 'x0': X0, 'y0': Y0, 'z0': Z0,
                   'num_steps': NUM_STEPS, 'user_key': USER_KEY},
        'note': 'Generated by rerun_experiments.py after Steps 2-4 fixes (random nonce, '
                'corrected avalanche test, PKCS#7 partial-block fix).',
    },
    'table1_text_metrics': table1,
    'table2_text_comparison': table2,
    'table3_avalanche': table3,
    'table4_key_sensitivity': table4,
    'table5_image_metrics': table5_img,
    'table_image_differential': table_diff,
    'table6_nist': table6,
    'table_param_sensitivity': table_param,
    'table_performance': perf_rows,
}

out_path = os.path.join('INASS', 'revised_experiments.json')
os.makedirs('INASS', exist_ok=True)
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print(f"\nAll experiments complete. Results written to {out_path}")
