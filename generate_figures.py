"""
Generate Academic Publication-Quality Figures
for the Quantum-Ascon-DNA Cipher Project.

Generates 27 figures covering:
  - Quantum 3D Logistic Map analysis
  - DNA encoding/permutation visualization
  - Encryption analysis and histograms
  - Method comparison charts
  - System architecture diagram
  - Ascon-specific visualizations

All figures saved as 300 DPI PNGs in ./figures/
"""

import sys
import os
import math
import hashlib
import numpy as np

# --- Matplotlib backend MUST be set before importing pyplot ---
import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.colors import ListedColormap, Normalize
from matplotlib.cm import ScalarMappable
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

# --- Import core module ---
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quantum_ascon_core as qac

# =============================================================
# Publication Style
# =============================================================
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'font.size': 12,
    'axes.labelsize': 14,
    'axes.titlesize': 15,
    'axes.titleweight': 'bold',
    'axes.grid': True,
    'grid.alpha': 0.3,
    'grid.linestyle': '--',
    'legend.fontsize': 11,
    'figure.dpi': 300,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.15,
})

# =============================================================
# Parameters
# =============================================================
X0, Y0, Z0 = 0.45, 0.12, 0.13
ALPHA, BETA = 3.78, 0.15
NUM_STEPS = 10000
USER_KEY = "academic_test_key_2024"
FIG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figures')

os.makedirs(FIG_DIR, exist_ok=True)

# =============================================================
# Pre-compute shared data
# =============================================================
print("Pre-computing quantum chaotic data...")
chaotic_bytes, xs, ys, zs = qac.quantum_logistic_3d(X0, Y0, Z0, ALPHA, BETA, NUM_STEPS)
print(f"  Trajectories: {len(xs)} points, Chaotic bytes: {len(chaotic_bytes)}")

# Perturbed trajectory for sensitivity analysis
PERTURB = 1e-14
chaotic_bytes_p, xs_p, ys_p, zs_p = qac.quantum_logistic_3d(
    X0 + PERTURB, Y0, Z0, ALPHA, BETA, NUM_STEPS
)

# Encrypt test text for analysis figures
TEST_TEXT = ("The quick brown fox jumps over the lazy dog. "
             "This sentence tests all 26 letters of the English alphabet. "
             "Quantum-Ascon-DNA cipher provides AEAD security with chaotic "
             "confusion and DNA-based diffusion for robust encryption.")

enc_dna = qac.encrypt_text(TEST_TEXT, USER_KEY, ALPHA, BETA, X0, Y0, Z0,
                           NUM_STEPS, method='ascon_dna')
enc_std = qac.encrypt_text(TEST_TEXT, USER_KEY, ALPHA, BETA, X0, Y0, Z0,
                           NUM_STEPS, method='ascon_standard')

plaintext_bytes = list(TEST_TEXT.encode('utf-8'))
cipher_dna_bytes = enc_dna['ciphertext_list']
cipher_std_bytes = enc_std['ciphertext_list']

# Compute metrics for both methods
metrics_dna = qac.calc_all_metrics(plaintext_bytes, cipher_dna_bytes)
metrics_std = qac.calc_all_metrics(plaintext_bytes, cipher_std_bytes)

print("Pre-computation complete.\n")

total_figs = 27
fig_count = 0


def save_fig(fig, filename):
    """Save figure and close it."""
    global fig_count
    fig_count += 1
    filepath = os.path.join(FIG_DIR, filename)
    fig.savefig(filepath, dpi=300)
    plt.close(fig)
    print(f"  -> Saved: {filename}")


# =============================================================
# Fig 01: 3D Quantum Logistic Map Attractor
# =============================================================
print(f"[1/{total_figs}] Generating Fig01_quantum_3d_attractor...")
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')
N = len(xs)
colors = np.linspace(0, 1, N)
sc = ax.scatter(xs, ys, zs, c=colors, cmap='plasma', s=0.3, alpha=0.6)
ax.set_xlabel('X(t)')
ax.set_ylabel('Y(t)')
ax.set_zlabel('Z(t)')
ax.set_title('3D Quantum Logistic Map Attractor')
cbar = fig.colorbar(sc, ax=ax, shrink=0.6, pad=0.1)
cbar.set_label('Iteration (normalized)')
ax.view_init(elev=25, azim=45)
save_fig(fig, 'Fig01_quantum_3d_attractor.png')


# =============================================================
# Fig 02: Phase Plane X vs Y
# =============================================================
print(f"[2/{total_figs}] Generating Fig02_quantum_phase_xy...")
fig, ax = plt.subplots(figsize=(8, 6))
ax.scatter(xs, ys, c=np.linspace(0, 1, len(xs)), cmap='viridis', s=0.2, alpha=0.5)
ax.set_xlabel('X(t)')
ax.set_ylabel('Y(t)')
ax.set_title('Quantum Map Phase Plane: X vs Y')
save_fig(fig, 'Fig02_quantum_phase_xy.png')


# =============================================================
# Fig 03: Phase Plane X vs Z
# =============================================================
print(f"[3/{total_figs}] Generating Fig03_quantum_phase_xz...")
fig, ax = plt.subplots(figsize=(8, 6))
ax.scatter(xs, zs, c=np.linspace(0, 1, len(xs)), cmap='inferno', s=0.2, alpha=0.5)
ax.set_xlabel('X(t)')
ax.set_ylabel('Z(t)')
ax.set_title('Quantum Map Phase Plane: X vs Z')
save_fig(fig, 'Fig03_quantum_phase_xz.png')


# =============================================================
# Fig 04: Phase Plane Y vs Z
# =============================================================
print(f"[4/{total_figs}] Generating Fig04_quantum_phase_yz...")
fig, ax = plt.subplots(figsize=(8, 6))
ax.scatter(ys, zs, c=np.linspace(0, 1, len(ys)), cmap='magma', s=0.2, alpha=0.5)
ax.set_xlabel('Y(t)')
ax.set_ylabel('Z(t)')
ax.set_title('Quantum Map Phase Plane: Y vs Z')
save_fig(fig, 'Fig04_quantum_phase_yz.png')


# =============================================================
# Fig 05a/b/c: Time Series X, Y, Z
# =============================================================
TSERIES_N = 500

print(f"[5/{total_figs}] Generating Fig05a_quantum_timeseries_x...")
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(range(TSERIES_N), xs[:TSERIES_N], linewidth=0.6, color='#1f77b4')
ax.set_xlabel('Step (t)')
ax.set_ylabel('X(t)')
ax.set_title('Quantum Logistic Map: X(t) Time Series')
ax.set_xlim(0, TSERIES_N)
save_fig(fig, 'Fig05a_quantum_timeseries_x.png')

print(f"[6/{total_figs}] Generating Fig05b_quantum_timeseries_y...")
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(range(TSERIES_N), ys[:TSERIES_N], linewidth=0.6, color='#ff7f0e')
ax.set_xlabel('Step (t)')
ax.set_ylabel('Y(t)')
ax.set_title('Quantum Logistic Map: Y(t) Time Series')
ax.set_xlim(0, TSERIES_N)
save_fig(fig, 'Fig05b_quantum_timeseries_y.png')

print(f"[7/{total_figs}] Generating Fig05c_quantum_timeseries_z...")
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(range(TSERIES_N), zs[:TSERIES_N], linewidth=0.6, color='#2ca02c')
ax.set_xlabel('Step (t)')
ax.set_ylabel('Z(t)')
ax.set_title('Quantum Logistic Map: Z(t) Time Series')
ax.set_xlim(0, TSERIES_N)
save_fig(fig, 'Fig05c_quantum_timeseries_z.png')


# =============================================================
# Fig 06: Discretized Chaotic Bytes (Stem)
# =============================================================
print(f"[8/{total_figs}] Generating Fig06_quantum_discretized...")
fig, ax = plt.subplots(figsize=(12, 4))
stem_n = 500
markerline, stemlines, baseline = ax.stem(
    range(stem_n), chaotic_bytes[:stem_n],
    linefmt='-', markerfmt='o', basefmt='k-'
)
plt.setp(stemlines, linewidth=0.4, color='steelblue', alpha=0.7)
plt.setp(markerline, markersize=1.5, color='navy')
ax.set_xlabel('Index')
ax.set_ylabel('Byte Value (0-255)')
ax.set_title('Discretized Chaotic Bytes (First 500)')
ax.set_xlim(0, stem_n)
ax.set_ylim(0, 260)
save_fig(fig, 'Fig06_quantum_discretized.png')


# =============================================================
# Fig 07: Sensitivity (Butterfly Effect)
# =============================================================
print(f"[9/{total_figs}] Generating Fig07_quantum_sensitivity...")
SENS_N = 200
diff = np.abs(xs[:SENS_N + 1] - xs_p[:SENS_N + 1])
diff[diff == 0] = 1e-20  # avoid log(0)
fig, ax = plt.subplots(figsize=(10, 5))
ax.semilogy(range(SENS_N + 1), diff, linewidth=0.8, color='crimson')
ax.set_xlabel('Step (t)')
ax.set_ylabel('|X$_1$(t) - X$_2$(t)|  (log scale)')
ax.set_title(f'Sensitivity to Initial Conditions ($\\Delta x_0 = 10^{{-14}}$)')
ax.axhline(y=PERTURB, color='gray', linestyle=':', linewidth=0.8, label=f'Initial perturbation = {PERTURB}')
ax.legend(loc='lower right')
ax.set_xlim(0, SENS_N)
save_fig(fig, 'Fig07_quantum_sensitivity.png')


# =============================================================
# Fig 08: Two Trajectories Overlaid
# =============================================================
print(f"[10/{total_figs}] Generating Fig08_quantum_two_trajectories...")
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(range(SENS_N + 1), xs[:SENS_N + 1], linewidth=0.7, color='#1f77b4',
        label='Original ($x_0 = 0.45$)', alpha=0.9)
ax.plot(range(SENS_N + 1), xs_p[:SENS_N + 1], linewidth=0.7, color='#d62728',
        label=f'Perturbed ($x_0 = 0.45 + 10^{{-14}}$)', alpha=0.9, linestyle='--')
ax.set_xlabel('Step (t)')
ax.set_ylabel('X(t)')
ax.set_title('Two X(t) Trajectories: Butterfly Effect Demonstration')
ax.legend(loc='upper right')
ax.set_xlim(0, SENS_N)
save_fig(fig, 'Fig08_quantum_two_trajectories.png')


# =============================================================
# Fig 09: DNA Encoding Rules Heatmap
# =============================================================
print(f"[11/{total_figs}] Generating Fig09_dna_encoding_rules...")
fig, ax = plt.subplots(figsize=(8, 6))

# DNA_ENCODE is 8x4, values 0=A,1=T,2=G,3=C
encode_table = np.array(qac.DNA_ENCODE, dtype=int)

# Custom colormap: A=green, T=red, G=blue, C=yellow
dna_colors = ['#2ecc71', '#e74c3c', '#3498db', '#f1c40f']
dna_cmap = ListedColormap(dna_colors)

im = ax.imshow(encode_table, cmap=dna_cmap, vmin=0, vmax=3, aspect='auto')
ax.set_xlabel('Input 2-bit Value')
ax.set_ylabel('Rule Index')
ax.set_xticks(range(4))
ax.set_xticklabels(['00', '01', '10', '11'])
ax.set_yticks(range(8))
ax.set_yticklabels([f'Rule {i}' for i in range(8)])
ax.set_title('DNA Encoding Rules (Watson-Crick)')

# Annotate each cell
base_names = ['A', 'T', 'G', 'C']
for i in range(8):
    for j in range(4):
        val = encode_table[i, j]
        text_color = 'white' if val in [1, 2] else 'black'
        ax.text(j, i, base_names[val], ha='center', va='center',
                fontsize=14, fontweight='bold', color=text_color)

# Legend
legend_patches = [
    mpatches.Patch(color='#2ecc71', label='A (Adenine)'),
    mpatches.Patch(color='#e74c3c', label='T (Thymine)'),
    mpatches.Patch(color='#3498db', label='G (Guanine)'),
    mpatches.Patch(color='#f1c40f', label='C (Cytosine)'),
]
ax.legend(handles=legend_patches, loc='upper right', bbox_to_anchor=(1.35, 1.0))
save_fig(fig, 'Fig09_dna_encoding_rules.png')


# =============================================================
# Fig 10: DNA Pipeline Visualization
# =============================================================
print(f"[12/{total_figs}] Generating Fig10_dna_pipeline...")
fig, axes = plt.subplots(7, 1, figsize=(14, 16), constrained_layout=True)
fig.suptitle('DNA Dynamic Permutation Pipeline (8-byte Block)', fontsize=16, fontweight='bold')

sample_block = np.array([0x48, 0x65, 0x6C, 0x6C, 0x6F, 0x21, 0x41, 0x42], dtype=np.uint8)
block_len = len(sample_block)
dna_len = block_len * 4
round_idx = 0
key_len = len(chaotic_bytes)

# Step labels
step_labels = [
    'Step 1: Encode to DNA',
    'Step 2: Watson-Crick Complement',
    'Step 3: Fisher-Yates Shuffle',
    'Step 4: Two-Point Crossover',
    'Step 5: XOR with Key DNA',
    'Step 6: Decode to Bytes',
    'Step 7: Final Permuted Block',
]

dna_base_colors = {0: '#2ecc71', 1: '#e74c3c', 2: '#3498db', 3: '#f1c40f'}
dna_base_names = {0: 'A', 1: 'T', 2: 'G', 3: 'C'}

# --- Step 1: Encode ---
rule = int(chaotic_bytes[round_idx % key_len]) % 8
dna = qac.bytes_to_dna(sample_block, rule)

def plot_dna_bars(ax_obj, dna_arr, title):
    """Plot DNA bases as colored bars."""
    n = len(dna_arr)
    for i in range(n):
        base = int(dna_arr[i]) % 4
        ax_obj.bar(i, 1, color=dna_base_colors[base], edgecolor='white', linewidth=0.3)
        if n <= 40:
            ax_obj.text(i, 0.5, dna_base_names[base], ha='center', va='center',
                        fontsize=7, fontweight='bold')
    ax_obj.set_xlim(-0.5, n - 0.5)
    ax_obj.set_ylim(0, 1)
    ax_obj.set_title(title, fontsize=11, fontweight='bold')
    ax_obj.set_yticks([])
    ax_obj.set_xlabel('DNA Base Position')
    ax_obj.grid(False)

plot_dna_bars(axes[0], dna, step_labels[0])

# --- Step 2: Complement ---
complement_flag = int(chaotic_bytes[(round_idx + 1) % key_len]) % 2 == 1
if complement_flag:
    dna_comp = qac.DNA_COMPLEMENT[dna]
else:
    dna_comp = dna.copy()
plot_dna_bars(axes[1], dna_comp, step_labels[1] + (' (Applied)' if complement_flag else ' (Skipped)'))

# --- Step 3: Shuffle ---
seed_start = (round_idx * 4) % key_len
seed_vals = np.zeros(dna_len, dtype=int)
for i in range(dna_len):
    seed_vals[i] = int(chaotic_bytes[(seed_start + i) % key_len])
perm = qac.generate_dna_permutation(seed_vals, dna_len)
dna_shuffled = np.zeros(dna_len, dtype=np.int8)
for i in range(dna_len):
    dna_shuffled[perm[i]] = dna_comp[i]
plot_dna_bars(axes[2], dna_shuffled, step_labels[2])

# --- Step 4: Crossover ---
half = dna_len // 2
cp = int(chaotic_bytes[(round_idx + 3) % key_len]) % max(1, half)
dna_crossover = dna_shuffled.copy()
for i in range(cp, half):
    dna_crossover[i], dna_crossover[i + half] = dna_crossover[i + half], dna_crossover[i]
plot_dna_bars(axes[3], dna_crossover, step_labels[3])

# --- Step 5: XOR with key DNA ---
key_start = round_idx % key_len
key_block = np.zeros(block_len, dtype=np.uint8)
for i in range(block_len):
    key_block[i] = chaotic_bytes[(key_start + i) % key_len]
key_dna = qac.bytes_to_dna(key_block, rule)
dna_xored = np.zeros(dna_len, dtype=np.int8)
for i in range(dna_len):
    dna_xored[i] = dna_crossover[i] ^ key_dna[i]
plot_dna_bars(axes[4], dna_xored, step_labels[4])

# --- Step 6: Decode ---
decoded = qac.dna_to_bytes(dna_xored, rule)
ax6 = axes[5]
for i in range(len(decoded)):
    ax6.bar(i, decoded[i], color='#8e44ad', edgecolor='white', width=0.8)
    ax6.text(i, decoded[i] + 3, f'0x{int(decoded[i]) & 0xFF:02X}', ha='center', fontsize=8)
ax6.set_title(step_labels[5], fontsize=11, fontweight='bold')
ax6.set_xlabel('Byte Position')
ax6.set_ylabel('Value')
ax6.set_xlim(-0.5, block_len - 0.5)
ax6.grid(True, alpha=0.3, linestyle='--')

# --- Step 7: Compare original vs final ---
ax7 = axes[6]
x_pos = np.arange(block_len)
width = 0.35
bars1 = ax7.bar(x_pos - width / 2, sample_block, width, label='Original', color='#3498db', edgecolor='white')
bars2 = ax7.bar(x_pos + width / 2, [int(v) & 0xFF for v in decoded], width, label='Permuted', color='#e74c3c', edgecolor='white')
ax7.set_title(step_labels[6], fontsize=11, fontweight='bold')
ax7.set_xlabel('Byte Position')
ax7.set_ylabel('Value')
ax7.set_xticks(x_pos)
ax7.legend()
ax7.grid(True, alpha=0.3, linestyle='--')

save_fig(fig, 'Fig10_dna_pipeline.png')


# =============================================================
# Fig 11: DNA Shuffle Mapping
# =============================================================
print(f"[13/{total_figs}] Generating Fig11_dna_shuffle_mapping...")
fig, ax = plt.subplots(figsize=(8, 8))
n_bases = 32
orig_pos = np.arange(n_bases)
shuffled_pos = perm[:n_bases]
ax.scatter(orig_pos, shuffled_pos, c=orig_pos, cmap='tab20', s=60, edgecolors='black', linewidth=0.5, zorder=3)
ax.plot([0, n_bases - 1], [0, n_bases - 1], 'k--', alpha=0.3, linewidth=0.8, label='Identity (no shuffle)')
for i in range(n_bases):
    ax.annotate('', xy=(orig_pos[i], shuffled_pos[i]),
                xytext=(orig_pos[i], orig_pos[i]),
                arrowprops=dict(arrowstyle='->', color='gray', alpha=0.3, lw=0.5))
ax.set_xlabel('Original Position')
ax.set_ylabel('Shuffled Position')
ax.set_title('DNA Fisher-Yates Shuffle Mapping (32 Bases)')
ax.legend(loc='upper left')
ax.set_xlim(-0.5, n_bases - 0.5)
ax.set_ylim(-0.5, n_bases - 0.5)
ax.set_aspect('equal')
save_fig(fig, 'Fig11_dna_shuffle_mapping.png')


# =============================================================
# Fig 12: Text Byte Comparison (Plaintext vs Ciphertext)
# =============================================================
print(f"[14/{total_figs}] Generating Fig12_text_byte_comparison...")
fig, ax = plt.subplots(figsize=(14, 5))
show_n = min(80, len(plaintext_bytes), len(cipher_dna_bytes))
x_idx = np.arange(show_n)
ax.bar(x_idx - 0.2, plaintext_bytes[:show_n], width=0.4, color='#3498db',
       alpha=0.8, label='Plaintext')
ax.bar(x_idx + 0.2, cipher_dna_bytes[:show_n], width=0.4, color='#e74c3c',
       alpha=0.8, label='Ciphertext (Ascon-DNA)')
ax.set_xlabel('Byte Index')
ax.set_ylabel('Byte Value (0-255)')
ax.set_title('Plaintext vs Ciphertext: First 80 Bytes')
ax.legend(loc='upper right')
ax.set_xlim(-0.5, show_n - 0.5)
ax.set_ylim(0, 260)
save_fig(fig, 'Fig12_text_byte_comparison.png')


# =============================================================
# Fig 13a: Plaintext Histogram
# =============================================================
print(f"[15/{total_figs}] Generating Fig13a_plaintext_histogram...")
fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(plaintext_bytes, bins=256, range=(0, 256), color='#3498db', edgecolor='none', alpha=0.85)
ax.set_xlabel('Byte Value')
ax.set_ylabel('Frequency')
ax.set_title('Plaintext Byte Value Distribution')
ax.set_xlim(0, 256)
save_fig(fig, 'Fig13a_plaintext_histogram.png')


# =============================================================
# Fig 13b: Ciphertext Histogram
# =============================================================
print(f"[16/{total_figs}] Generating Fig13b_ciphertext_histogram...")
fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(cipher_dna_bytes, bins=256, range=(0, 256), color='#e74c3c', edgecolor='none', alpha=0.85)
ax.axhline(y=len(cipher_dna_bytes) / 256, color='green', linestyle='--', linewidth=1.2,
           label=f'Ideal uniform = {len(cipher_dna_bytes) / 256:.2f}')
ax.set_xlabel('Byte Value')
ax.set_ylabel('Frequency')
ax.set_title('Ciphertext Byte Value Distribution (Ascon-DNA)')
ax.legend(loc='upper right')
ax.set_xlim(0, 256)
save_fig(fig, 'Fig13b_ciphertext_histogram.png')


# =============================================================
# Fig 14a-g: Method Comparison Bar Charts
# =============================================================
def comparison_bar(metric_key, fig_name, title, ideal_val=None, higher_better=True):
    """Generate a comparison bar chart for a single metric."""
    val_dna = metrics_dna.get(metric_key, 0)
    val_std = metrics_std.get(metric_key, 0)

    fig, ax = plt.subplots(figsize=(7, 5))
    methods = ['Ascon-DNA\n(Quantum+DNA)', 'Ascon-Standard\n(Quantum only)']
    vals = [val_dna, val_std]
    colors = ['#2ecc71', '#3498db']
    bars = ax.bar(methods, vals, color=colors, edgecolor='white', width=0.5)

    # Add value labels on bars
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + abs(bar.get_height()) * 0.02,
                f'{val:.6f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

    if ideal_val is not None:
        ax.axhline(y=ideal_val, color='red', linestyle='--', linewidth=1.0,
                   label=f'Ideal = {ideal_val}')
        ax.legend(loc='upper right')

    ax.set_ylabel(metric_key)
    ax.set_title(title)
    save_fig(fig, fig_name)


print(f"[17/{total_figs}] Generating Fig14a_comparison_npcr...")
comparison_bar('NPCR', 'Fig14a_comparison_npcr.png',
               'NPCR Comparison', ideal_val=0.996094, higher_better=True)

print(f"[18/{total_figs}] Generating Fig14b_comparison_uaci...")
comparison_bar('UACI', 'Fig14b_comparison_uaci.png',
               'UACI Comparison', ideal_val=0.334635, higher_better=True)

print(f"[19/{total_figs}] Generating Fig14c_comparison_entropy...")
comparison_bar('Shannon Entropy [Encrypted]', 'Fig14c_comparison_entropy.png',
               'Shannon Entropy [Encrypted] Comparison', ideal_val=8.0, higher_better=True)

print(f"[20/{total_figs}] Generating Fig14d_comparison_correlation...")
comparison_bar('Correlation Coefficient', 'Fig14d_comparison_correlation.png',
               'Correlation Coefficient Comparison', ideal_val=0.0, higher_better=False)

print(f"[21/{total_figs}] Generating Fig14e_comparison_eq...")
comparison_bar('Encryption Quality', 'Fig14e_comparison_eq.png',
               'Encryption Quality Comparison')

print(f"[22/{total_figs}] Generating Fig14f_comparison_hamming...")
comparison_bar('Hamming Distance', 'Fig14f_comparison_hamming.png',
               'Hamming Distance Comparison')

print(f"[23/{total_figs}] Generating Fig14g_comparison_mse...")
comparison_bar('Mean Squared Error', 'Fig14g_comparison_mse.png',
               'Mean Squared Error Comparison')


# =============================================================
# Fig 15: System Architecture Flowchart
# =============================================================
print(f"[24/{total_figs}] Generating Fig15_system_architecture...")
fig, ax = plt.subplots(figsize=(16, 10))
ax.set_xlim(0, 16)
ax.set_ylim(0, 10)
ax.axis('off')
ax.set_title('Quantum-Ascon-DNA Cipher: System Architecture', fontsize=16, fontweight='bold', pad=20)

# Color scheme
c_input = '#3498db'      # blue for inputs
c_process = '#27ae60'    # green for processing
c_output = '#e74c3c'     # red for output
c_crypto = '#8e44ad'     # purple for crypto

def draw_box(ax_obj, x, y, w, h, text, color, fontsize=10):
    """Draw a fancy box with centered text."""
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15",
                         facecolor=color, edgecolor='black', linewidth=1.5, alpha=0.85)
    ax_obj.add_patch(box)
    ax_obj.text(x + w / 2, y + h / 2, text, ha='center', va='center',
                fontsize=fontsize, fontweight='bold', color='white',
                wrap=True)

def draw_arrow(ax_obj, x1, y1, x2, y2):
    """Draw a fancy arrow between two points."""
    arrow = FancyArrowPatch((x1, y1), (x2, y2),
                            arrowstyle='->', mutation_scale=20,
                            linewidth=2, color='#2c3e50')
    ax_obj.add_patch(arrow)

# Row 1: Inputs
draw_box(ax, 0.5, 8.5, 3, 1, 'User Key\n(Password)', c_input)
draw_box(ax, 4.5, 8.5, 3, 1, 'Plaintext\n(Data)', c_input)
draw_box(ax, 9.5, 8.5, 3, 1, 'Quantum Params\n($\\alpha, \\beta, x_0, y_0, z_0$)', c_input)

# Row 2: Key derivation & Quantum map
draw_box(ax, 1.5, 6.5, 3.5, 1, 'SHA-256\nKey Derivation', c_process)
draw_box(ax, 9, 6.5, 4, 1, '3D Quantum\nLogistic Map', c_process)

# Row 3: Derived keys & chaotic sequence
draw_box(ax, 0.3, 4.5, 2.5, 1, 'Ascon Key\n(128-bit)', c_crypto)
draw_box(ax, 3.2, 4.5, 2.5, 1, 'Ascon Nonce\n(128-bit)', c_crypto)
draw_box(ax, 9.5, 4.5, 3, 1, 'Chaotic\nSequence', c_process)

# Row 4: DNA + Ascon
draw_box(ax, 6.5, 2.5, 4, 1, 'DNA Dynamic Permutation\n(Pre-processing)', c_process)

# Row 5: Ascon AEAD
draw_box(ax, 4, 0.5, 4.5, 1, 'Ascon-128 AEAD\nEncryption', c_crypto)

# Row 6: Output
draw_box(ax, 10, 0.5, 2.5, 1, 'Ciphertext', c_output)
draw_box(ax, 13, 0.5, 2.5, 1, 'Auth Tag\n(128-bit)', c_output)

# Arrows
# User Key -> SHA-256
draw_arrow(ax, 2.0, 8.5, 3.0, 7.5)
# Plaintext -> DNA
draw_arrow(ax, 6.0, 8.5, 7.5, 3.5)
# Quantum Params -> Quantum Map
draw_arrow(ax, 11.0, 8.5, 11.0, 7.5)
# SHA-256 -> Ascon Key
draw_arrow(ax, 2.5, 6.5, 1.55, 5.5)
# SHA-256 -> Ascon Nonce
draw_arrow(ax, 4.0, 6.5, 4.45, 5.5)
# Quantum Map -> Chaotic Sequence
draw_arrow(ax, 11.0, 6.5, 11.0, 5.5)
# Chaotic Sequence -> DNA Permutation
draw_arrow(ax, 10.0, 4.5, 9.5, 3.5)
# DNA -> Ascon
draw_arrow(ax, 8.0, 2.5, 7.0, 1.5)
# Ascon Key -> Ascon
draw_arrow(ax, 1.55, 4.5, 5.0, 1.5)
# Ascon Nonce -> Ascon
draw_arrow(ax, 4.45, 4.5, 5.5, 1.5)
# Ascon -> Ciphertext
draw_arrow(ax, 8.5, 1.0, 10.0, 1.0)
# Ascon -> Auth Tag
draw_arrow(ax, 8.5, 0.8, 13.0, 0.8)

save_fig(fig, 'Fig15_system_architecture.png')


# =============================================================
# Fig 16: Diamond2 vs Quantum-Ascon-DNA Comparison Table
# =============================================================
print(f"[25/{total_figs}] Generating Fig16_comparison_diamond2_vs_quantum...")
fig, ax = plt.subplots(figsize=(12, 6))
ax.axis('off')
ax.set_title('Comparison: Diamond2 vs Quantum-Ascon-DNA', fontsize=16, fontweight='bold', pad=20)

table_data = [
    ['Feature',           'Diamond2',              'Quantum-Ascon-DNA'],
    ['Chaos System',      'Lorenz 3D/4D',          '3D Quantum Logistic'],
    ['Block Cipher',      'Diamond2 S-box',        'Ascon-128 AEAD'],
    ['Authentication',    'None',                   '128-bit Tag'],
    ['Mode',              'CFB',                    'AEAD (Sponge)'],
    ['Key Derivation',    'Raw Chaos',              'SHA-256'],
    ['DNA Block Size',    '16 bytes',               '8 bytes'],
    ['NIST Standard',     'No',                     'Yes (2023)'],
]

# Build the table
col_colors = ['#2c3e50', '#3498db', '#27ae60']
cell_colors = []
for i, row in enumerate(table_data):
    if i == 0:
        cell_colors.append(['#2c3e50'] * 3)
    else:
        cell_colors.append(['#ecf0f1', '#d5e8f0', '#d5f0db'])

table = ax.table(
    cellText=table_data,
    cellLoc='center',
    loc='center',
    cellColours=cell_colors,
)
table.auto_set_font_size(False)
table.set_fontsize(12)
table.scale(1.0, 2.0)

# Style header row
for j in range(3):
    cell = table[0, j]
    cell.set_text_props(fontweight='bold', color='white', fontsize=13)

# Style data rows
for i in range(1, len(table_data)):
    table[i, 0].set_text_props(fontweight='bold')

save_fig(fig, 'Fig16_comparison_diamond2_vs_quantum.png')


# =============================================================
# Fig 17: Radar Chart (Spider Chart)
# =============================================================
print(f"[26/{total_figs}] Generating Fig17_radar_chart...")

# Select 5 metrics for comparison, normalize to [0, 1]
radar_labels = ['NPCR', 'UACI', 'Entropy', 'Enc. Quality', 'Hamming Dist.']

# Ideal values for normalization
npcr_ideal = 1.0
uaci_ideal = 0.334635
entropy_ideal = 8.0
eq_max = max(metrics_dna['Encryption Quality'], metrics_std['Encryption Quality'], 1)
hd_max = max(metrics_dna['Hamming Distance'], metrics_std['Hamming Distance'], 1)

vals_dna = [
    metrics_dna['NPCR'] / npcr_ideal,
    metrics_dna['UACI'] / uaci_ideal,
    metrics_dna['Shannon Entropy [Encrypted]'] / entropy_ideal,
    metrics_dna['Encryption Quality'] / eq_max,
    metrics_dna['Hamming Distance'] / hd_max,
]
vals_std = [
    metrics_std['NPCR'] / npcr_ideal,
    metrics_std['UACI'] / uaci_ideal,
    metrics_std['Shannon Entropy [Encrypted]'] / entropy_ideal,
    metrics_std['Encryption Quality'] / eq_max,
    metrics_std['Hamming Distance'] / hd_max,
]

# Clamp to [0, 1]
vals_dna = [min(1.0, max(0.0, v)) for v in vals_dna]
vals_std = [min(1.0, max(0.0, v)) for v in vals_std]

num_vars = len(radar_labels)
angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
angles += angles[:1]  # close the polygon
vals_dna += vals_dna[:1]
vals_std += vals_std[:1]

fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
ax.set_theta_offset(np.pi / 2)
ax.set_theta_direction(-1)
ax.set_rlabel_position(0)
plt.xticks(angles[:-1], radar_labels, fontsize=12)
plt.yticks([0.2, 0.4, 0.6, 0.8, 1.0], ['0.2', '0.4', '0.6', '0.8', '1.0'],
           color='grey', size=9)
plt.ylim(0, 1.1)

ax.plot(angles, vals_dna, 'o-', linewidth=2, label='Ascon-DNA', color='#2ecc71')
ax.fill(angles, vals_dna, alpha=0.15, color='#2ecc71')
ax.plot(angles, vals_std, 's--', linewidth=2, label='Ascon-Standard', color='#3498db')
ax.fill(angles, vals_std, alpha=0.15, color='#3498db')

ax.set_title('Normalized Security Metrics Comparison', fontsize=15, fontweight='bold', pad=25)
ax.legend(loc='upper right', bbox_to_anchor=(1.25, 1.1))
save_fig(fig, 'Fig17_radar_chart.png')


# =============================================================
# Fig 18: Ascon 5-bit S-box Visualization
# =============================================================
print(f"[27/{total_figs}] Generating Fig18_ascon_sbox...")

# Compute the Ascon 5-bit S-box lookup table (32 entries)
# The S-box is applied bitwise across 5 words, so we compute
# it for all 32 possible 5-bit inputs.
sbox_table = np.zeros(32, dtype=int)
for inp in range(32):
    # Extract 5 bits: b4 b3 b2 b1 b0 correspond to x0 x1 x2 x3 x4
    x0 = (inp >> 4) & 1
    x1 = (inp >> 3) & 1
    x2 = (inp >> 2) & 1
    x3 = (inp >> 1) & 1
    x4 = inp & 1

    # pS layer (algebraic form from Ascon specification)
    x0 ^= x4
    x4 ^= x3
    x2 ^= x1
    t0 = (~x0 & 1) & x1
    t1 = (~x1 & 1) & x2
    t2 = (~x2 & 1) & x3
    t3 = (~x3 & 1) & x4
    t4 = (~x4 & 1) & x0
    x0 ^= t1
    x1 ^= t2
    x2 ^= t3
    x3 ^= t4
    x4 ^= t0
    x1 ^= x0
    x0 ^= x4
    x3 ^= x2
    x2 = (~x2) & 1

    sbox_table[inp] = (x0 << 4) | (x1 << 3) | (x2 << 2) | (x3 << 1) | x4

# Reshape into 4x8 grid for display
sbox_grid = sbox_table.reshape(4, 8)

fig, ax = plt.subplots(figsize=(12, 6))
cmap = plt.cm.get_cmap('RdYlBu_r', 32)
im = ax.imshow(sbox_grid, cmap=cmap, aspect='auto', vmin=0, vmax=31)

# Labels
ax.set_xticks(range(8))
ax.set_xticklabels([f'{i:03b}' for i in range(8)], fontsize=10)
ax.set_yticks(range(4))
ax.set_yticklabels([f'{i:02b}' for i in range(4)], fontsize=10)
ax.set_xlabel('Lower 3 bits of input', fontsize=12)
ax.set_ylabel('Upper 2 bits of input', fontsize=12)
ax.set_title('Ascon 5-bit S-box (32-entry Substitution Table)', fontsize=15, fontweight='bold')

# Annotate each cell with input -> output
for i in range(4):
    for j in range(8):
        inp_val = i * 8 + j
        out_val = sbox_grid[i, j]
        ax.text(j, i, f'{inp_val:02d}\n$\\downarrow$\n{out_val:02d}',
                ha='center', va='center', fontsize=9, fontweight='bold',
                color='white' if out_val > 20 or out_val < 8 else 'black')

cbar = fig.colorbar(im, ax=ax, shrink=0.8)
cbar.set_label('Output Value (0-31)')
save_fig(fig, 'Fig18_ascon_sbox.png')


# =============================================================
# Summary
# =============================================================
print(f"\n{'='*60}")
print(f"Figure generation complete: {fig_count}/{total_figs} figures saved.")
print(f"Output directory: {FIG_DIR}")
print(f"{'='*60}")
