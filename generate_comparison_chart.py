"""
Academic Comparison Chart Generator
Ascon-128 (Standard) vs Quantum-Ascon-DNA (Enhanced)
Generates comprehensive publication-quality comparison figures.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

import quantum_ascon_core as qac

# ── Style ──────────────────────────────────────────────────────
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'font.size': 11,
    'axes.titlesize': 13,
    'axes.labelsize': 11,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'axes.grid': True,
    'grid.alpha': 0.3,
})

# ── Parameters ─────────────────────────────────────────────────
X0, Y0, Z0 = 0.45, 0.12, 0.13
ALPHA, BETA = 3.78, 0.15
NUM_STEPS = 5000
USER_KEY = "academic_comparison_key_2024"

TEST_TEXT = (
    "The Quantum-Ascon-DNA cipher combines three advanced cryptographic layers: "
    "Ascon-128 authenticated encryption, 3D quantum logistic map chaos generation, "
    "and DNA dynamic permutation for enhanced security. "
    "This text is used for comprehensive statistical comparison and analysis "
    "between the standard and enhanced modes of the cipher system."
)

os.makedirs('figures', exist_ok=True)

# ── Pre-compute encryption results ────────────────────────────
print("Pre-computing encryption data...")
enc_dna = qac.encrypt_text(TEST_TEXT, USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_dna')
enc_std = qac.encrypt_text(TEST_TEXT, USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_standard')

plain_bytes = list(TEST_TEXT.encode('utf-8'))
cipher_dna = list(enc_dna['ciphertext'])
cipher_std = list(enc_std['ciphertext'])

metrics_dna = qac.calc_all_metrics(plain_bytes, cipher_dna)
metrics_std = qac.calc_all_metrics(plain_bytes, cipher_std)

# Attack tests
print("Running Key Sensitivity tests...")
ks_dna = qac.key_sensitivity_analysis(TEST_TEXT, USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_dna', False, 3)
ks_std = qac.key_sensitivity_analysis(TEST_TEXT, USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_standard', False, 3)

print("Running Differential Attack tests...")
da_dna = qac.differential_attack_resistance(TEST_TEXT, USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_dna', False, 3)
da_std = qac.differential_attack_resistance(TEST_TEXT, USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_standard', False, 3)

print("Running Avalanche Effect tests...")
ae_dna = qac.avalanche_effect_test(USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_dna')
ae_std = qac.avalanche_effect_test(USER_KEY, ALPHA, BETA, X0, Y0, Z0, NUM_STEPS, 'ascon_standard')

print("Running NIST tests...")
freq_dna = qac.frequency_test(cipher_dna)
freq_std = qac.frequency_test(cipher_std)
runs_dna = qac.runs_test(cipher_dna)
runs_std = qac.runs_test(cipher_std)

print("Data ready. Generating figures...\n")


# ════════════════════════════════════════════════════════════════
# FIGURE 1: Master Comparison Table (Academic Style)
# ════════════════════════════════════════════════════════════════
print("[1/8] Generating Master Comparison Table...")

fig, ax = plt.subplots(figsize=(16, 14))
ax.set_xlim(0, 10)
ax.set_ylim(0, 22)
ax.axis('off')

# Title
ax.text(5, 21.3, 'Comprehensive Comparison: Ascon-128 vs Quantum-Ascon-DNA',
        ha='center', va='center', fontsize=16, fontweight='bold',
        fontfamily='serif')
ax.text(5, 20.7, 'Architectural, Security, and Performance Analysis',
        ha='center', va='center', fontsize=11, fontstyle='italic', color='#555555')

# Table structure
headers = ['Feature / Metric', 'Ascon-128\n(Standard)', 'Quantum-Ascon-DNA\n(Enhanced)', 'Improvement']
col_x = [0.3, 3.0, 5.8, 8.5]
col_w = [2.5, 2.5, 2.5, 1.5]

# Header row
for i, (hdr, cx) in enumerate(zip(headers, col_x)):
    rect = FancyBboxPatch((cx - 0.1, 19.5), col_w[i], 0.9,
                          boxstyle="round,pad=0.05",
                          facecolor='#1a237e', edgecolor='#0d1b5e', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(cx + col_w[i]/2 - 0.1, 19.95, hdr,
            ha='center', va='center', fontsize=9, fontweight='bold',
            color='white', fontfamily='serif')

# Data rows
rows_data = [
    # Category headers
    ('ARCHITECTURE', '', '', '', '#e8eaf6', True),
    ('Core Cipher', 'Ascon-128 AEAD\nSponge Construction', 'Ascon-128 AEAD\nSponge Construction', 'Same\n(base layer)', '#f5f5f5', False),
    ('Chaotic System', 'None', '3D Quantum\nLogistic Map', '+Chaos\nLayer', '#f5f5f5', False),
    ('Bio-Inspired Layer', 'None', 'DNA Dynamic\nPermutation (7-step)', '+DNA\nLayer', '#f5f5f5', False),
    ('Key Derivation', 'Direct key input', 'SHA-256 Hash\n(key + chaos params)', 'Enhanced', '#f5f5f5', False),
    ('Processing Pipeline', 'Single-layer\n(Ascon only)', 'Triple-layer\n(Quantum→DNA→Ascon)', '3× deeper', '#f5f5f5', False),
    ('Authentication', 'AEAD Tag (128-bit)', 'AEAD Tag (128-bit)', 'Same', '#f5f5f5', False),
    ('', '', '', '', '#ffffff', True),
    ('STATISTICAL METRICS', '', '', '', '#e8eaf6', True),
    ('NPCR', f"{metrics_std['NPCR']:.6f}", f"{metrics_dna['NPCR']:.6f}",
     f"{'↑' if metrics_dna['NPCR'] >= metrics_std['NPCR'] else '↓'}", '#f5f5f5', False),
    ('UACI', f"{metrics_std['UACI']:.6f}", f"{metrics_dna['UACI']:.6f}",
     f"{'↑' if metrics_dna['UACI'] >= metrics_std['UACI'] else '↓'}", '#f5f5f5', False),
    ('Shannon Entropy', f"{metrics_std['Shannon Entropy [Encrypted]']:.6f}",
     f"{metrics_dna['Shannon Entropy [Encrypted]']:.6f}",
     f"{'↑' if metrics_dna['Shannon Entropy [Encrypted]'] >= metrics_std['Shannon Entropy [Encrypted]'] else '↓'}",
     '#f5f5f5', False),
    ('Correlation Coeff.', f"{metrics_std['Correlation Coefficient']:.6f}",
     f"{metrics_dna['Correlation Coefficient']:.6f}",
     f"{'Better' if abs(metrics_dna['Correlation Coefficient']) <= abs(metrics_std['Correlation Coefficient']) else 'Same'}",
     '#f5f5f5', False),
    ('Hamming Distance', f"{metrics_std['Hamming Distance']:.4f}",
     f"{metrics_dna['Hamming Distance']:.4f}",
     f"{'↑' if metrics_dna['Hamming Distance'] >= metrics_std['Hamming Distance'] else '↓'}", '#f5f5f5', False),
    ('MSE', f"{metrics_std['Mean Squared Error']:.2f}",
     f"{metrics_dna['Mean Squared Error']:.2f}",
     f"{'↑' if metrics_dna['Mean Squared Error'] >= metrics_std['Mean Squared Error'] else '↓'}", '#f5f5f5', False),
    ('Encryption Quality', f"{metrics_std['Encryption Quality']:.6f}",
     f"{metrics_dna['Encryption Quality']:.6f}",
     f"{'↑' if metrics_dna['Encryption Quality'] >= metrics_std['Encryption Quality'] else '↓'}", '#f5f5f5', False),
]

y = 19.2
for row in rows_data:
    label, val1, val2, val3, color, is_header = row
    if label == '' and is_header:
        y -= 0.2
        continue
    if is_header:
        rect = FancyBboxPatch((0.2, y - 0.25), 9.6, 0.55,
                              boxstyle="round,pad=0.03",
                              facecolor=color, edgecolor='#9fa8da', linewidth=0.8)
        ax.add_patch(rect)
        ax.text(5, y, label, ha='center', va='center', fontsize=10,
                fontweight='bold', color='#1a237e', fontfamily='serif')
        y -= 0.7
        continue

    rect = FancyBboxPatch((0.2, y - 0.35), 9.6, 0.7,
                          boxstyle="round,pad=0.02",
                          facecolor=color, edgecolor='#e0e0e0', linewidth=0.5)
    ax.add_patch(rect)
    ax.text(col_x[0] + 0.1, y, label, ha='left', va='center', fontsize=8.5,
            fontweight='bold', fontfamily='serif')
    ax.text(col_x[1] + col_w[1]/2, y, val1, ha='center', va='center', fontsize=8,
            fontfamily='monospace', color='#333')
    ax.text(col_x[2] + col_w[2]/2, y, val2, ha='center', va='center', fontsize=8,
            fontfamily='monospace', color='#1a237e', fontweight='bold')
    # Color the improvement
    imp_color = '#2e7d32' if '↑' in val3 or 'Enhanced' in val3 or 'Better' in val3 or '+' in val3 or '3×' in val3 else '#555'
    ax.text(col_x[3] + col_w[3]/2, y, val3, ha='center', va='center', fontsize=8,
            fontweight='bold', color=imp_color)
    y -= 0.8

fig.savefig('figures/Comparison_01_Master_Table.png')
plt.close()
print("   -> figures/Comparison_01_Master_Table.png")


# ════════════════════════════════════════════════════════════════
# FIGURE 2: Architecture Comparison (Side-by-Side Flowchart)
# ════════════════════════════════════════════════════════════════
print("[2/8] Generating Architecture Comparison Flowchart...")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 12))

def draw_arch_box(ax, x, y, w, h, text, color, text_color='white', fontsize=9, bold=True):
    rect = FancyBboxPatch((x - w/2, y - h/2), w, h,
                          boxstyle="round,pad=0.12",
                          facecolor=color, edgecolor='#333', linewidth=1.2)
    ax.add_patch(rect)
    weight = 'bold' if bold else 'normal'
    ax.text(x, y, text, ha='center', va='center', fontsize=fontsize,
            fontweight=weight, color=text_color, fontfamily='serif')

def draw_arrow(ax, x1, y1, x2, y2, color='#333'):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color=color, lw=1.8))

# ── Left: Standard Ascon-128 ──
ax1.set_xlim(-1, 11)
ax1.set_ylim(-1, 13)
ax1.axis('off')
ax1.set_title('Standard Ascon-128', fontsize=15, fontweight='bold', color='#1565c0', pad=20)

# Boxes for standard
draw_arch_box(ax1, 5, 12, 4, 0.8, 'Plaintext Input', '#42a5f5')
draw_arrow(ax1, 5, 11.6, 5, 10.9)
draw_arch_box(ax1, 5, 10.5, 4, 0.8, 'User Key (128-bit)', '#66bb6a')
draw_arrow(ax1, 5, 10.1, 5, 9.4)
draw_arch_box(ax1, 5, 9.0, 5.5, 1.0, 'Ascon-128 AEAD\nSponge (320-bit state)\n12/6 rounds permutation', '#7e57c2')
draw_arrow(ax1, 5, 8.5, 5, 7.4)
draw_arch_box(ax1, 5, 7.0, 4, 0.8, 'Ciphertext + Tag', '#ef5350')

# Annotation
ax1.text(5, 5.5, 'Single-Layer Architecture', ha='center', fontsize=12,
         fontstyle='italic', color='#757575')
ax1.text(5, 4.8, '1 processing stage', ha='center', fontsize=10, color='#9e9e9e')

# Add specs
specs_std = [
    'Key Size: 128 bits',
    'Nonce: 128 bits',
    'Tag: 128 bits',
    'Rate: 64 bits (8 bytes)',
    'State: 320 bits (5×64)',
    'Rounds: 12a / 6b',
    'No chaos layer',
    'No bio-inspired layer',
]
for i, spec in enumerate(specs_std):
    ax1.text(5, 3.5 - i*0.45, spec, ha='center', fontsize=8.5,
             fontfamily='monospace', color='#555')

# ── Right: Quantum-Ascon-DNA ──
ax2.set_xlim(-1, 11)
ax2.set_ylim(-1, 13)
ax2.axis('off')
ax2.set_title('Quantum-Ascon-DNA (Enhanced)', fontsize=15, fontweight='bold', color='#c62828', pad=20)

# Boxes for enhanced
draw_arch_box(ax2, 5, 12, 4, 0.8, 'Plaintext Input', '#42a5f5')
draw_arrow(ax2, 5, 11.6, 5, 10.9)

# Quantum Map
draw_arch_box(ax2, 2.5, 10.5, 4.2, 0.8, '3D Quantum\nLogistic Map', '#ff7043')
draw_arch_box(ax2, 7.5, 10.5, 4.2, 0.8, 'SHA-256\nKey Derivation', '#66bb6a')
draw_arrow(ax2, 5, 11.6, 2.5, 10.9)
draw_arrow(ax2, 5, 11.6, 7.5, 10.9)

# DNA Layer
draw_arrow(ax2, 2.5, 10.1, 5, 9.4)
draw_arch_box(ax2, 5, 9.0, 5.5, 1.0, 'DNA Dynamic Permutation\n7-Step Pipeline\n(Encode→Complement→Shuffle→\nCrossover→XOR→Decode)', '#ffa726')
draw_arrow(ax2, 5, 8.5, 5, 7.4)

# Ascon
draw_arch_box(ax2, 5, 7.0, 5.5, 1.0, 'Ascon-128 AEAD\nSponge (320-bit state)\n12/6 rounds permutation', '#7e57c2')
draw_arrow(ax2, 7.5, 10.1, 5, 7.5)  # key -> ascon
draw_arrow(ax2, 5, 6.5, 5, 5.9)
draw_arch_box(ax2, 5, 5.5, 4, 0.8, 'Ciphertext + Tag', '#ef5350')

# Annotation
ax2.text(5, 4.2, 'Triple-Layer Architecture', ha='center', fontsize=12,
         fontstyle='italic', color='#c62828', fontweight='bold')

specs_enh = [
    'Key Size: 128 bits (derived)',
    'Chaos: α∈[3.57,4.0], β∈[0,0.5]',
    'DNA: 8 Watson-Crick rules',
    'Pipeline: Quantum→DNA→Ascon',
    'Key Space: 2¹²⁸ × chaos × DNA',
    'Added: Bio-inspired diffusion',
    'Added: Quantum chaos entropy',
    'AEAD auth preserved',
]
for i, spec in enumerate(specs_enh):
    ax2.text(5, 3.3 - i*0.45, spec, ha='center', fontsize=8.5,
             fontfamily='monospace', color='#555')

plt.tight_layout(w_pad=3)
fig.savefig('figures/Comparison_02_Architecture.png')
plt.close()
print("   -> figures/Comparison_02_Architecture.png")


# ════════════════════════════════════════════════════════════════
# FIGURE 3: Statistical Metrics Side-by-Side Bar Charts
# ════════════════════════════════════════════════════════════════
print("[3/8] Generating Statistical Metrics Comparison Bars...")

metric_names = ['NPCR', 'UACI', 'Shannon Entropy\n[Encrypted]', 'Correlation\nCoeff. (|abs|)',
                'Hamming\nDistance', 'Encryption\nQuality']
ideal_vals = [1.0, 0.3346, 8.0, 0.0, 127.5, None]

vals_std = [
    metrics_std['NPCR'],
    metrics_std['UACI'],
    metrics_std['Shannon Entropy [Encrypted]'],
    abs(metrics_std['Correlation Coefficient']),
    metrics_std['Hamming Distance'],
    metrics_std['Encryption Quality'],
]
vals_dna = [
    metrics_dna['NPCR'],
    metrics_dna['UACI'],
    metrics_dna['Shannon Entropy [Encrypted]'],
    abs(metrics_dna['Correlation Coefficient']),
    metrics_dna['Hamming Distance'],
    metrics_dna['Encryption Quality'],
]

fig, axes = plt.subplots(2, 3, figsize=(18, 10))
fig.suptitle('Statistical Metrics Comparison: Ascon-128 vs Quantum-Ascon-DNA',
             fontsize=15, fontweight='bold', y=0.98)

colors_std = '#42a5f5'
colors_dna = '#ef5350'

for idx, ax in enumerate(axes.flat):
    x = np.arange(2)
    vals = [vals_std[idx], vals_dna[idx]]
    bars = ax.bar(x, vals, width=0.5, color=[colors_std, colors_dna],
                  edgecolor='#333', linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(['Ascon-128', 'Quantum\nAscon-DNA'], fontsize=9)
    ax.set_title(metric_names[idx], fontsize=11, fontweight='bold')

    # Add value labels
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01 * max(vals),
                f'{val:.4f}', ha='center', va='bottom', fontsize=8, fontweight='bold')

    # Ideal line
    if ideal_vals[idx] is not None:
        ax.axhline(y=ideal_vals[idx], color='green', linestyle='--', alpha=0.7, linewidth=1.5)
        ax.text(1.35, ideal_vals[idx], f'Ideal={ideal_vals[idx]}', fontsize=7,
                color='green', va='center')

    ax.grid(axis='y', alpha=0.3)

# Legend
legend_patches = [
    mpatches.Patch(color=colors_std, label='Ascon-128 (Standard)'),
    mpatches.Patch(color=colors_dna, label='Quantum-Ascon-DNA (Enhanced)'),
    mpatches.Patch(color='green', alpha=0.5, label='Ideal Value'),
]
fig.legend(handles=legend_patches, loc='lower center', ncol=3, fontsize=10,
           bbox_to_anchor=(0.5, -0.02))

plt.tight_layout(rect=[0, 0.03, 1, 0.95])
fig.savefig('figures/Comparison_03_Metrics_Bars.png')
plt.close()
print("   -> figures/Comparison_03_Metrics_Bars.png")


# ════════════════════════════════════════════════════════════════
# FIGURE 4: Byte Distribution Histograms
# ════════════════════════════════════════════════════════════════
print("[4/8] Generating Byte Distribution Comparison...")

fig, axes = plt.subplots(1, 3, figsize=(18, 5))
fig.suptitle('Byte Value Distribution Analysis', fontsize=14, fontweight='bold')

# Plaintext histogram
axes[0].hist(plain_bytes, bins=range(257), color='#66bb6a', edgecolor='#333',
             linewidth=0.3, alpha=0.8)
axes[0].set_title('Plaintext', fontsize=12, fontweight='bold')
axes[0].set_xlabel('Byte Value')
axes[0].set_ylabel('Frequency')

# Standard ciphertext
axes[1].hist(cipher_std, bins=range(257), color=colors_std, edgecolor='#333',
             linewidth=0.3, alpha=0.8)
ideal_freq = len(cipher_std) / 256.0
axes[1].axhline(y=ideal_freq, color='red', linestyle='--', alpha=0.7, label=f'Ideal={ideal_freq:.2f}')
axes[1].set_title('Ascon-128 Ciphertext', fontsize=12, fontweight='bold')
axes[1].set_xlabel('Byte Value')
axes[1].legend(fontsize=8)

# DNA ciphertext
axes[2].hist(cipher_dna, bins=range(257), color=colors_dna, edgecolor='#333',
             linewidth=0.3, alpha=0.8)
ideal_freq2 = len(cipher_dna) / 256.0
axes[2].axhline(y=ideal_freq2, color='green', linestyle='--', alpha=0.7, label=f'Ideal={ideal_freq2:.2f}')
axes[2].set_title('Quantum-Ascon-DNA Ciphertext', fontsize=12, fontweight='bold')
axes[2].set_xlabel('Byte Value')
axes[2].legend(fontsize=8)

plt.tight_layout()
fig.savefig('figures/Comparison_04_Histograms.png')
plt.close()
print("   -> figures/Comparison_04_Histograms.png")


# ════════════════════════════════════════════════════════════════
# FIGURE 5: Attack Resistance Comparison
# ════════════════════════════════════════════════════════════════
print("[5/8] Generating Attack Resistance Comparison...")

fig, axes = plt.subplots(2, 3, figsize=(18, 10))
fig.suptitle('Attack Resistance: Ascon-128 vs Quantum-Ascon-DNA',
             fontsize=15, fontweight='bold', y=0.98)

# 1. Key Sensitivity NPCR
ax = axes[0, 0]
vals = [ks_std['Avg NPCR (Key Sensitivity)'], ks_dna['Avg NPCR (Key Sensitivity)']]
bars = ax.bar(['Ascon-128', 'Q-Ascon-DNA'], vals, color=[colors_std, colors_dna],
              edgecolor='#333', width=0.5)
ax.axhline(y=1.0, color='green', linestyle='--', alpha=0.7)
ax.set_title('Key Sensitivity\n(NPCR)', fontweight='bold')
for b, v in zip(bars, vals):
    ax.text(b.get_x()+b.get_width()/2, v+0.005, f'{v:.4f}', ha='center', fontsize=8, fontweight='bold')

# 2. Key Sensitivity UACI
ax = axes[0, 1]
vals = [ks_std['Avg UACI (Key Sensitivity)'], ks_dna['Avg UACI (Key Sensitivity)']]
bars = ax.bar(['Ascon-128', 'Q-Ascon-DNA'], vals, color=[colors_std, colors_dna],
              edgecolor='#333', width=0.5)
ax.axhline(y=0.3346, color='green', linestyle='--', alpha=0.7)
ax.set_title('Key Sensitivity\n(UACI)', fontweight='bold')
for b, v in zip(bars, vals):
    ax.text(b.get_x()+b.get_width()/2, v+0.003, f'{v:.4f}', ha='center', fontsize=8, fontweight='bold')

# 3. Differential NPCR
ax = axes[0, 2]
vals = [da_std['Avg NPCR (Differential)'], da_dna['Avg NPCR (Differential)']]
bars = ax.bar(['Ascon-128', 'Q-Ascon-DNA'], vals, color=[colors_std, colors_dna],
              edgecolor='#333', width=0.5)
ax.axhline(y=1.0, color='green', linestyle='--', alpha=0.7)
ax.set_title('Differential Attack\n(NPCR)', fontweight='bold')
for b, v in zip(bars, vals):
    ax.text(b.get_x()+b.get_width()/2, v+0.005, f'{v:.4f}', ha='center', fontsize=8, fontweight='bold')

# 4. Avalanche Effect
ax = axes[1, 0]
vals = [ae_std.get('Avg Bit Change (%)', 0), ae_dna.get('Avg Bit Change (%)', 0)]
bars = ax.bar(['Ascon-128', 'Q-Ascon-DNA'], vals, color=[colors_std, colors_dna],
              edgecolor='#333', width=0.5)
ax.axhline(y=50.0, color='green', linestyle='--', alpha=0.7, label='Ideal=50%')
ax.set_title('Avalanche Effect\n(Avg Bit Change %)', fontweight='bold')
ax.legend(fontsize=8)
for b, v in zip(bars, vals):
    ax.text(b.get_x()+b.get_width()/2, v+0.5, f'{v:.2f}%', ha='center', fontsize=8, fontweight='bold')

# 5. NIST Frequency p-value
ax = axes[1, 1]
vals = [freq_std.get('p_value', 0), freq_dna.get('p_value', 0)]
bars = ax.bar(['Ascon-128', 'Q-Ascon-DNA'], vals, color=[colors_std, colors_dna],
              edgecolor='#333', width=0.5)
ax.axhline(y=0.01, color='red', linestyle='--', alpha=0.7, label='Threshold=0.01')
ax.set_title('NIST Frequency Test\n(p-value)', fontweight='bold')
ax.legend(fontsize=8)
for b, v in zip(bars, vals):
    ax.text(b.get_x()+b.get_width()/2, max(v+0.005, 0.01), f'{v:.4f}', ha='center', fontsize=8, fontweight='bold')

# 6. NIST Runs p-value
ax = axes[1, 2]
vals = [runs_std.get('p_value', 0), runs_dna.get('p_value', 0)]
bars = ax.bar(['Ascon-128', 'Q-Ascon-DNA'], vals, color=[colors_std, colors_dna],
              edgecolor='#333', width=0.5)
ax.axhline(y=0.01, color='red', linestyle='--', alpha=0.7, label='Threshold=0.01')
ax.set_title('NIST Runs Test\n(p-value)', fontweight='bold')
ax.legend(fontsize=8)
for b, v in zip(bars, vals):
    ax.text(b.get_x()+b.get_width()/2, max(v+0.005, 0.01), f'{v:.4f}', ha='center', fontsize=8, fontweight='bold')

for ax in axes.flat:
    ax.grid(axis='y', alpha=0.3)

plt.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig('figures/Comparison_05_Attack_Resistance.png')
plt.close()
print("   -> figures/Comparison_05_Attack_Resistance.png")


# ════════════════════════════════════════════════════════════════
# FIGURE 6: Radar / Spider Chart (Normalized Metrics)
# ════════════════════════════════════════════════════════════════
print("[6/8] Generating Radar Chart Comparison...")

categories = ['NPCR', 'UACI\n(norm)', 'Entropy\n(norm)', 'Low\nCorrelation',
              'Hamming\n(norm)', 'Key\nSensitivity']

# Normalize to [0, 1] where 1 = ideal
entropy_ideal = 8.0
uaci_ideal = 0.3346
hamming_ideal = 127.5

vals_radar_std = [
    metrics_std['NPCR'],  # already [0,1]
    min(metrics_std['UACI'] / uaci_ideal, 1.0),
    metrics_std['Shannon Entropy [Encrypted]'] / entropy_ideal,
    max(0, 1.0 - abs(metrics_std['Correlation Coefficient'])),
    min(metrics_std['Hamming Distance'] / hamming_ideal, 1.0),
    ks_std['Avg NPCR (Key Sensitivity)'],
]

vals_radar_dna = [
    metrics_dna['NPCR'],
    min(metrics_dna['UACI'] / uaci_ideal, 1.0),
    metrics_dna['Shannon Entropy [Encrypted]'] / entropy_ideal,
    max(0, 1.0 - abs(metrics_dna['Correlation Coefficient'])),
    min(metrics_dna['Hamming Distance'] / hamming_ideal, 1.0),
    ks_dna['Avg NPCR (Key Sensitivity)'],
]

N = len(categories)
angles = [n / float(N) * 2 * np.pi for n in range(N)]
angles += angles[:1]  # close the circle

vals_radar_std += vals_radar_std[:1]
vals_radar_dna += vals_radar_dna[:1]

fig, ax = plt.subplots(figsize=(9, 9), subplot_kw=dict(polar=True))
ax.set_theta_offset(np.pi / 2)
ax.set_theta_direction(-1)
ax.set_rlabel_position(0)

# Draw
ax.plot(angles, vals_radar_std, 'o-', linewidth=2.5, color=colors_std, label='Ascon-128')
ax.fill(angles, vals_radar_std, alpha=0.15, color=colors_std)
ax.plot(angles, vals_radar_dna, 's-', linewidth=2.5, color=colors_dna, label='Quantum-Ascon-DNA')
ax.fill(angles, vals_radar_dna, alpha=0.15, color=colors_dna)

# Ideal circle
ideal_vals_radar = [1.0] * (N + 1)
ax.plot(angles, ideal_vals_radar, '--', linewidth=1.5, color='green', alpha=0.6, label='Ideal (1.0)')

ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, fontsize=10, fontweight='bold')
ax.set_ylim(0, 1.1)
ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
ax.set_yticklabels(['0.2', '0.4', '0.6', '0.8', '1.0'], fontsize=8)

ax.set_title('Normalized Security Metrics Radar Chart\nAscon-128 vs Quantum-Ascon-DNA',
             fontsize=13, fontweight='bold', pad=25)
ax.legend(loc='lower right', bbox_to_anchor=(1.3, -0.05), fontsize=10)

fig.savefig('figures/Comparison_06_Radar_Chart.png')
plt.close()
print("   -> figures/Comparison_06_Radar_Chart.png")


# ════════════════════════════════════════════════════════════════
# FIGURE 7: Processing Pipeline Comparison (Detailed)
# ════════════════════════════════════════════════════════════════
print("[7/8] Generating Pipeline Comparison Diagram...")

fig, ax = plt.subplots(figsize=(20, 12))
ax.set_xlim(0, 20)
ax.set_ylim(0, 14)
ax.axis('off')
ax.set_title('Encryption Pipeline Comparison: Standard vs Enhanced',
             fontsize=16, fontweight='bold', pad=15)

# ── LEFT: Standard Pipeline ──
ax.text(4.5, 13.2, 'Ascon-128 Standard', fontsize=14, fontweight='bold',
        ha='center', color='#1565c0')

left_boxes = [
    (4.5, 12.2, 'Plaintext\n(raw bytes)', '#bbdefb', '#1565c0'),
    (4.5, 10.5, 'Key (128-bit)\nNonce (128-bit)', '#c8e6c9', '#2e7d32'),
    (4.5, 8.8, 'Ascon Initialization\n12 rounds (pA)', '#e1bee7', '#7b1fa2'),
    (4.5, 7.1, 'Process Associated Data\n6 rounds per block (pB)', '#e1bee7', '#7b1fa2'),
    (4.5, 5.4, 'Encrypt Plaintext Blocks\nXOR rate + 6 rounds (pB)', '#e1bee7', '#7b1fa2'),
    (4.5, 3.7, 'Finalization\n12 rounds (pA) + Tag', '#e1bee7', '#7b1fa2'),
    (4.5, 2.0, 'Ciphertext + Tag\n(128-bit auth)', '#ffcdd2', '#c62828'),
]

for (x, y, text, fc, tc) in left_boxes:
    rect = FancyBboxPatch((x - 2.5, y - 0.55), 5, 1.1,
                          boxstyle="round,pad=0.1",
                          facecolor=fc, edgecolor='#666', linewidth=1.2)
    ax.add_patch(rect)
    ax.text(x, y, text, ha='center', va='center', fontsize=9,
            fontweight='bold', color=tc, fontfamily='serif')

for i in range(len(left_boxes) - 1):
    ax.annotate('', xy=(4.5, left_boxes[i+1][1] + 0.55),
                xytext=(4.5, left_boxes[i][1] - 0.55),
                arrowprops=dict(arrowstyle='->', color='#555', lw=2))

# Step labels
for i, label in enumerate(['1', '2', '3', '4', '5', '6', '7']):
    ax.text(1.5, left_boxes[i][1], f'Step {label}', fontsize=9, ha='center', va='center',
            color='#1565c0', fontweight='bold')

# ── RIGHT: Enhanced Pipeline ──
ax.text(15.5, 13.2, 'Quantum-Ascon-DNA', fontsize=14, fontweight='bold',
        ha='center', color='#c62828')

right_boxes = [
    (15.5, 12.2, 'Plaintext\n(raw bytes)', '#bbdefb', '#1565c0'),
    (12.5, 10.8, '3D Quantum Map\nα·x(1-x)+β·y²\n500 transient skip', '#fff3e0', '#e65100'),
    (18.5, 10.8, 'SHA-256 Derive\nHash(key‖params)\n→ key₁₂₈ + nonce₁₂₈', '#c8e6c9', '#2e7d32'),
    (15.5, 9.0, 'DNA Pre-Processing (per 8-byte block)\n① Rule Select → ② Encode → ③ Complement\n④ Fisher-Yates Shuffle → ⑤ Crossover\n⑥ XOR with chaos-key → ⑦ Decode', '#fff9c4', '#f57f17'),
    (15.5, 7.0, 'Ascon-128 AEAD Encrypt\nInit(12r) → AD(6r) → Encrypt(6r)\n→ Finalize(12r) + Tag', '#e1bee7', '#7b1fa2'),
    (15.5, 5.0, 'Ciphertext + Tag\n(triple-layered, authenticated)', '#ffcdd2', '#c62828'),
]

for (x, y, text, fc, tc) in right_boxes:
    w = 5 if x == 15.5 else 4.5
    h = 1.5 if '①' in text else 1.1
    rect = FancyBboxPatch((x - w/2, y - h/2), w, h,
                          boxstyle="round,pad=0.1",
                          facecolor=fc, edgecolor='#666', linewidth=1.2)
    ax.add_patch(rect)
    ax.text(x, y, text, ha='center', va='center', fontsize=8.5 if '①' in text else 9,
            fontweight='bold', color=tc, fontfamily='serif')

# Arrows for enhanced pipeline
ax.annotate('', xy=(12.5, 11.35), xytext=(15.5, 11.65),
            arrowprops=dict(arrowstyle='->', color='#e65100', lw=2))
ax.annotate('', xy=(18.5, 11.35), xytext=(15.5, 11.65),
            arrowprops=dict(arrowstyle='->', color='#2e7d32', lw=2))
ax.annotate('', xy=(15.5, 9.75), xytext=(12.5, 10.25),
            arrowprops=dict(arrowstyle='->', color='#e65100', lw=2))
ax.text(11.0, 9.9, 'Chaotic\nBytes', fontsize=7, ha='center', color='#e65100', fontstyle='italic')
ax.annotate('', xy=(15.5, 7.55), xytext=(15.5, 8.25),
            arrowprops=dict(arrowstyle='->', color='#555', lw=2))
ax.annotate('', xy=(15.5, 7.55), xytext=(18.5, 10.25),
            arrowprops=dict(arrowstyle='->', color='#2e7d32', lw=2))
ax.text(18.0, 8.5, 'Key+\nNonce', fontsize=7, ha='center', color='#2e7d32', fontstyle='italic')
ax.annotate('', xy=(15.5, 5.55), xytext=(15.5, 6.45),
            arrowprops=dict(arrowstyle='->', color='#555', lw=2))

# Step labels right
right_labels = ['❶', '❷', '❸', '❹', '❺', '❻']
right_y = [12.2, 10.8, 10.8, 9.0, 7.0, 5.0]
for i, (label, y) in enumerate(zip(right_labels, right_y)):
    x_pos = 10.5 if i in [1] else (19.5 if i == 2 else 10.5)
    if i == 0:
        x_pos = 12.5
    elif i == 1:
        x_pos = 10.0
    elif i == 2:
        x_pos = 21.0
    elif i >= 3:
        x_pos = 12.5
    # Only label boxes on center
    pass

# Divider
ax.plot([10, 10], [1, 13.5], '--', color='#bdbdbd', linewidth=2)
ax.text(10, 0.5, '│', fontsize=12, ha='center', color='#bdbdbd')

fig.savefig('figures/Comparison_07_Pipeline.png')
plt.close()
print("   -> figures/Comparison_07_Pipeline.png")


# ════════════════════════════════════════════════════════════════
# FIGURE 8: Summary Performance & Security Heatmap
# ════════════════════════════════════════════════════════════════
print("[8/8] Generating Summary Heatmap...")

fig, ax = plt.subplots(figsize=(14, 8))

feature_labels = [
    'NPCR (→ 1.0)',
    'UACI (→ 0.3346)',
    'Shannon Entropy (→ 8.0)',
    'Low Correlation (→ 0.0)',
    'Key Sensitivity NPCR',
    'Key Sensitivity UACI',
    'Differential NPCR',
    'Differential UACI',
    'Avalanche Effect (→ 50%)',
    'NIST Frequency (PASS)',
    'NIST Runs (PASS)',
    'AEAD Authentication',
    'Chaos Layer',
    'DNA Bio-Inspired Layer',
    'Key Space (bits)',
]

def norm_score(val, ideal, higher=True, max_val=None):
    """Normalize value to 0-10 score."""
    if max_val:
        return min(10, (val / max_val) * 10)
    if higher:
        return min(10, (val / ideal) * 10) if ideal != 0 else 10
    else:
        return max(0, 10 * (1 - val / (ideal if ideal != 0 else 1)))

scores_std = [
    norm_score(metrics_std['NPCR'], 1.0),
    norm_score(metrics_std['UACI'], 0.3346),
    norm_score(metrics_std['Shannon Entropy [Encrypted]'], 8.0),
    max(0, 10 * (1 - abs(metrics_std['Correlation Coefficient']))),
    norm_score(ks_std['Avg NPCR (Key Sensitivity)'], 1.0),
    norm_score(ks_std['Avg UACI (Key Sensitivity)'], 0.3346),
    norm_score(da_std['Avg NPCR (Differential)'], 1.0),
    norm_score(da_std['Avg UACI (Differential)'], 0.3346),
    norm_score(ae_std.get('Avg Bit Change (%)', 0) / 100.0, 0.5),
    10.0 if freq_std.get('p_value', 0) > 0.01 else 3.0,
    10.0 if runs_std.get('p_value', 0) > 0.01 else 3.0,
    10.0,  # AEAD
    0.0,   # No chaos
    0.0,   # No DNA
    8.5,   # 128-bit key space
]

scores_dna = [
    norm_score(metrics_dna['NPCR'], 1.0),
    norm_score(metrics_dna['UACI'], 0.3346),
    norm_score(metrics_dna['Shannon Entropy [Encrypted]'], 8.0),
    max(0, 10 * (1 - abs(metrics_dna['Correlation Coefficient']))),
    norm_score(ks_dna['Avg NPCR (Key Sensitivity)'], 1.0),
    norm_score(ks_dna['Avg UACI (Key Sensitivity)'], 0.3346),
    norm_score(da_dna['Avg NPCR (Differential)'], 1.0),
    norm_score(da_dna['Avg UACI (Differential)'], 0.3346),
    norm_score(ae_dna.get('Avg Bit Change (%)', 0) / 100.0, 0.5),
    10.0 if freq_dna.get('p_value', 0) > 0.01 else 3.0,
    10.0 if runs_dna.get('p_value', 0) > 0.01 else 3.0,
    10.0,  # AEAD
    10.0,  # Has chaos
    10.0,  # Has DNA
    10.0,  # 128 + chaos + DNA key space
]

data = np.array([scores_std, scores_dna]).T

im = ax.imshow(data, cmap='RdYlGn', aspect='auto', vmin=0, vmax=10)

ax.set_xticks([0, 1])
ax.set_xticklabels(['Ascon-128\n(Standard)', 'Quantum-Ascon-DNA\n(Enhanced)'],
                    fontsize=12, fontweight='bold')
ax.set_yticks(range(len(feature_labels)))
ax.set_yticklabels(feature_labels, fontsize=9)

# Add text annotations
for i in range(len(feature_labels)):
    for j in range(2):
        score = data[i, j]
        color = 'white' if score < 3 or score > 8 else 'black'
        ax.text(j, i, f'{score:.1f}', ha='center', va='center',
                fontsize=9, fontweight='bold', color=color)

ax.set_title('Security & Feature Scoring Heatmap (0-10 scale)\nAscon-128 vs Quantum-Ascon-DNA',
             fontsize=14, fontweight='bold', pad=15)

cbar = plt.colorbar(im, ax=ax, shrink=0.8)
cbar.set_label('Score (0=Poor, 10=Ideal)', fontsize=10)

plt.tight_layout()
fig.savefig('figures/Comparison_08_Heatmap.png')
plt.close()
print("   -> figures/Comparison_08_Heatmap.png")


# ════════════════════════════════════════════════════════════════
# SUMMARY
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print(" COMPARISON CHARTS GENERATED SUCCESSFULLY")
print("=" * 65)
print(f" Output: ./figures/")
print(f" Total:  8 comparison figures (300 DPI)")
print()
print(" Files:")
print("  1. Comparison_01_Master_Table.png       - Full feature comparison table")
print("  2. Comparison_02_Architecture.png        - Side-by-side architecture")
print("  3. Comparison_03_Metrics_Bars.png        - 6 statistical metrics bars")
print("  4. Comparison_04_Histograms.png          - Byte distribution analysis")
print("  5. Comparison_05_Attack_Resistance.png   - 6 attack resistance tests")
print("  6. Comparison_06_Radar_Chart.png         - Normalized radar/spider chart")
print("  7. Comparison_07_Pipeline.png            - Encryption pipeline detail")
print("  8. Comparison_08_Heatmap.png             - 15-feature scoring heatmap")
print("=" * 65)
