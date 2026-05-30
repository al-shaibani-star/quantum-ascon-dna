# Quantum-Ascon-DNA (QAD)

A lightweight authenticated-encryption scheme that enhances the NIST-standardised
**Ascon-128 AEAD** with two key-dependent diffusion stages: a **3D Quantum Logistic
Map** (3D-QLM) and a seven-step **DNA Dynamic Permutation** pipeline.

This repository contains the reference implementation and the experiment driver
that reproduces every table and figure of the paper *"A Lightweight Authenticated
Scheme Based on 3D Quantum Chaotic Maps and Bioinformatics for Enhancing
Ascon-128"* (IJIES, paper ID 20262569).

> **Note.** This codebase accompanies the journal submission. The DNA / 3D-QLM
> stages are *diffusion preprocessing only* — the formal cryptographic key space
> is fixed at **2^128** (the Ascon-128 long-term key). See the Standard AEAD
> Security Analysis section of the paper for the reduction argument.

---

## What is in this repository

| Path | What it is |
| --- | --- |
| [`quantum_ascon_core.py`](quantum_ascon_core.py) | The cipher core (~1,400 LoC). 3D-QLM chaos generation, eight DNA encoding rules, Watson–Crick complement, Fisher–Yates shuffle, single-point crossover, Ascon-128 AEAD, PKCS#7 padding, per-message CSPRNG nonce, and the full statistical-metric / attack-resistance suite |
| [`app.py`](app.py) | Streamlit UI for interactive encrypt/decrypt of text and RGB images, with built-in statistical analysis and comparison tabs |
| [`rerun_experiments.py`](rerun_experiments.py) | One-command driver that regenerates every metric in Tables 1–8 of the paper and writes them as JSON |
| [`generate_figures.py`](generate_figures.py) | Generates Figures 4–9 (300-DPI PNGs) |
| [`generate_comparison_chart.py`](generate_comparison_chart.py) | Generates the QAD-vs-Ascon comparison figures |
| [`generate_lena_figures.py`](generate_lena_figures.py) | Image-encryption demo (round-trip plus per-channel histograms) on a standard test image |
| [`requirements.txt`](requirements.txt) | Pinned Python dependencies |

---

## Quick start

```bash
# 1. Clone
git clone https://github.com/al-shaibani-star/quantum-ascon-dna.git
cd quantum-ascon-dna

# 2. Create a virtual environment (optional but recommended)
python -m venv .venv
.venv\Scripts\activate    # Windows
# source .venv/bin/activate  # Linux/macOS

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run a smoke test
python -c "import quantum_ascon_core as qac; enc = qac.encrypt_text('Hello QAD', 'mykey', 3.78, 0.15, 0.45, 0.12, 0.13, 10000); print('OK, ciphertext len =', len(enc['ciphertext']))"

# 5. Launch the Streamlit UI
streamlit run app.py

# 6. Re-run every paper experiment
python rerun_experiments.py
# Results are written to INASS/revised_experiments.json
```

---

## Reproducing the paper

The script `rerun_experiments.py` regenerates every numerical result of the
paper from scratch. All random seeds are pinned:

| Purpose | Seed |
| --- | --- |
| Experiment driver (test data, image gradients) | `42432` |
| Avalanche test plaintext | `0xA5C0` |
| Plaintext-bit positions in avalanche test | `0xBEEF` |
| Key-bit positions in avalanche test | `0xCAFE` |

Default chaotic-map parameters used throughout: `α = 3.78`, `β = 0.15`,
`(x₀, y₀, z₀) = (0.45, 0.12, 0.13)`, `N_steps = 10,000`, `N_skip = 500`.

### Test vector

A correct implementation must reproduce the following byte-for-byte:

```
user_key        : "IJIES-test-vector"
α, β            : 3.78, 0.15
x₀, y₀, z₀      : 0.45, 0.12, 0.13
N_steps         : 10000
plaintext       : "Hello, QAD reproducibility test." (32 bytes)
plaintext (hex) : 48656c6c6f2c2051414420726570726f6475636962696c69747920746573742e

Derived Ascon-128 key (hex): ebfa1fd0a14e2f307adda3a5753402b1
Test nonce            (hex): 00112233445566778899aabbccddeeff
Ciphertext (40 bytes, hex) : 0a7370ab260fde65e18a8ef21cd4c0c5a17a2836ead39109fb53ca5dca3586738fa6314e3fca17e1
Auth tag    (16 bytes, hex): 8b0c51e057d2d3667b3a491291dbdd41
```

`quantum_ascon_core.py` exposes a helper `_qad_encrypt_with_fixed_nonce(...)`
for reproducing this test vector with a fixed nonce.

---

## How it works

```text
                    ┌──────────────────────────────────────────────────────┐
                    │            QAD Encryption (Algorithm 1)              │
                    └──────────────────────────────────────────────────────┘

  User key Kᵤ  ──┐
  α, β, x₀,    ──┼──► SHA-256 ──► Kₐ (Ascon-128 key, 128 bits)
  y₀, z₀         │
                 │
  CSPRNG ──────────► N  (fresh per-message nonce, 128 bits)

  α, β, x₀, y₀, z₀ ──► 3D-QLM (N_steps iter, skip first N_skip) ──► chaotic byte stream

  Plaintext M  ──► PKCS#7 pad ──► block-wise DNA Dynamic Permutation
                                        │
                                        ▼
                                  Ascon-128.Enc(Kₐ, N, A, ·) ──► (Ciphertext, Tag)

  Output: (Ciphertext, Tag, N)
```

Decryption inverts each step **after** verifying the Ascon-128 tag, so that any
PKCS#7-padding mishap is caught by the AEAD authentication and cannot be used
as an oracle.

### Security claim

| Property | Source | Bound |
| --- | --- | --- |
| IND-CPA confidentiality | Ascon-128 (NIST SP 800-232) | inherited under fresh nonces |
| INT-CTXT ciphertext integrity | Ascon-128 tag | `q · 2⁻¹²⁸` for `q` forgery attempts |
| IND-CCA | IND-CPA + INT-CTXT (Bellare–Namprempre 2008) | ditto |
| Nonce safety | Birthday bound on 128-bit nonces | `q² / 2¹²⁹` collision probability |
| Nonce-misuse resistance | **NOT** provided — reusing a nonce under the same key breaks the scheme |

The 3D-QLM and DNA Dynamic Permutation stages add diffusion margins and
side-channel-template hardening, but do **not** enlarge the formal key space.

---

## Reproducibility commitments

The paper makes the following reproducibility commitments; they are honoured
here:

1. Full QAD implementation (`quantum_ascon_core.py`)
2. Standard Ascon-128 baseline (same module, `method='ascon_standard'`)
3. Driver script that regenerates every table/figure (`rerun_experiments.py`)
4. All random seeds documented (above)
5. Datasets are either deterministic synthetic gradients (regenerated from a
   seed) or standard public images; no proprietary input
6. Parameter settings documented as code constants
7. Execution environment recorded in `requirements.txt`
8. This README explains how to regenerate each table and figure

---

## License

MIT License — see [LICENSE](LICENSE).

---

## Author

**Hussein Ali Ismael (Al-Shaibani)**
Diyala University Presidency, University of Diyala, 32001, Iraq
Email: <Al-Shaibani@uodiyala.edu.iq>

---

## Citation

If you use this code in academic work, please cite the IJIES paper (citation
will be inserted on acceptance).
