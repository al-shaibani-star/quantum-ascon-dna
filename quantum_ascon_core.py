"""
Quantum-Ascon-DNA Cipher Core Module
Pure computation functions - no UI dependency
Supports: Ascon-128 AEAD + 3D Quantum Logistic Map + DNA Dynamic Permutation
"""

import collections
import math
import time
import hashlib
import secrets
import struct
import numpy
import numpy as np
from scipy.stats import variation
from sklearn.metrics import mean_squared_error
from scipy.stats import pearsonr
from PIL import Image
import io

# ============================================================
# DNA Encoding Constants (Watson-Crick Rules)
# Bases: A=0, T=1, G=2, C=3
# ============================================================
DNA_ENCODE = numpy.array([
    [0, 3, 2, 1],  # Rule 0: 00->A, 01->C, 10->G, 11->T
    [0, 2, 3, 1],  # Rule 1: 00->A, 01->G, 10->C, 11->T
    [3, 0, 1, 2],  # Rule 2: 00->C, 01->A, 10->T, 11->G
    [3, 1, 0, 2],  # Rule 3: 00->C, 01->T, 10->A, 11->G
    [2, 1, 0, 3],  # Rule 4: 00->G, 01->T, 10->A, 11->C
    [2, 0, 1, 3],  # Rule 5: 00->G, 01->A, 10->T, 11->C
    [1, 3, 2, 0],  # Rule 6: 00->T, 01->C, 10->G, 11->A
    [1, 2, 3, 0],  # Rule 7: 00->T, 01->G, 10->C, 11->A
], dtype=numpy.int8)

DNA_DECODE = numpy.zeros((8, 4), dtype=numpy.int8)
for _r in range(8):
    for _v in range(4):
        DNA_DECODE[_r, DNA_ENCODE[_r, _v]] = _v

DNA_COMPLEMENT = numpy.array([1, 0, 3, 2], dtype=numpy.int8)

# ============================================================
# Ascon-128 Constants
# ============================================================
ASCON_ROUND_CONSTANTS = [
    0x00000000000000f0, 0x00000000000000e1, 0x00000000000000d2,
    0x00000000000000c3, 0x00000000000000b4, 0x00000000000000a5,
    0x0000000000000096, 0x0000000000000087, 0x0000000000000078,
    0x0000000000000069, 0x000000000000005a, 0x000000000000004b,
]

ASCON_RATE = 8           # Ascon-128: rate = 64 bits = 8 bytes
ASCON_KEY_LEN = 16       # 128-bit key
ASCON_NONCE_LEN = 16     # 128-bit nonce
ASCON_TAG_LEN = 16       # 128-bit tag
ASCON_ROUNDS_A = 12      # initialization/finalization rounds
ASCON_ROUNDS_B = 6       # intermediate rounds (AD + plaintext)
ASCON_IV = 0x80400c0600000000  # IV for Ascon-128


# ============================================================
# Statistical Analysis Functions
# ============================================================

def hamming_distance(a, b):
    return sum(abs(e1 - e2) for e1, e2 in zip(a, b)) / len(a)


def getEachNPCRUACI(A, B):
    rows = len(A)
    sumNPCR = 0
    sumUACI = 0
    for i in range(rows):
        sumUACI += abs(A[i] - B[i])
        if A[i] != B[i]:
            sumNPCR += 1
    NPCR = sumNPCR / rows
    UACI = sumUACI / (255 * rows)
    return NPCR, UACI


def Encyption_Quality(A, B):
    rows = len(A)
    histxs = [0] * 256
    histys = [0] * 256
    for i in range(rows):
        x = A[i]
        y = B[i]
        histxs[x] += 1
        histys[y] += 1
    total = 0.0
    for i in range(256):
        total += abs(histxs[i] - histys[i])
    EQ = total / 256.0
    return EQ


def estimate_shannon_entropy(x):
    m = len(x)
    bases = collections.Counter([tmp_base for tmp_base in x])
    shannon_entropy_value = 0
    for base in bases:
        n_i = bases[base]
        p_i = n_i / float(m)
        entropy_i = p_i * (math.log(p_i, 2))
        shannon_entropy_value += entropy_i
    return shannon_entropy_value * -1


def calc_all_metrics(A, B):
    """Calculate all statistical metrics at once."""
    NPCR, UACI = getEachNPCRUACI(A, B)
    entropy_orig = estimate_shannon_entropy(A)
    entropy_enc = estimate_shannon_entropy(B)
    var_orig = variation(A, ddof=1)
    var_enc = variation(B, ddof=1)
    mse = mean_squared_error(np.asarray(A), np.asarray(B))
    corr, _ = pearsonr(A, B)
    eq = Encyption_Quality(A, B)
    hd = hamming_distance(A, B)
    return {
        'NPCR': round(NPCR, 6),
        'UACI': round(UACI, 6),
        'Shannon Entropy [Original]': round(entropy_orig, 6),
        'Shannon Entropy [Encrypted]': round(entropy_enc, 6),
        'Variation [Original]': round(var_orig, 6),
        'Variation [Encrypted]': round(var_enc, 6),
        'Mean Squared Error': round(mse, 6),
        'Correlation Coefficient': round(corr, 6),
        'Encryption Quality': round(eq, 6),
        'Hamming Distance': round(hd, 6),
    }


# ============================================================
# Image-Specific Statistical Functions
# ============================================================

def adjacent_pixel_correlation(channel, direction='horizontal', num_samples=3000):
    """Calculate correlation coefficient between adjacent pixels."""
    h, w = channel.shape
    if h < 2 or w < 2:
        return 0.0

    rng = np.random.default_rng(42)
    max_y = h - 1 if direction in ('vertical', 'diagonal') else h
    max_x = w - 1 if direction in ('horizontal', 'diagonal') else w
    num_samples = min(num_samples, max_y * max_x)

    ys = rng.integers(0, max_y, size=num_samples)
    xs = rng.integers(0, max_x, size=num_samples)

    x_vals = channel[ys, xs].astype(float)
    if direction == 'horizontal':
        y_vals = channel[ys, xs + 1].astype(float)
    elif direction == 'vertical':
        y_vals = channel[ys + 1, xs].astype(float)
    else:  # diagonal
        y_vals = channel[ys + 1, xs + 1].astype(float)

    if np.std(x_vals) == 0 or np.std(y_vals) == 0:
        return 0.0
    corr, _ = pearsonr(x_vals, y_vals)
    return corr


def histogram_uniformity_chi_square(channel):
    """Chi-square test for histogram uniformity. Lower = more uniform."""
    hist = np.histogram(channel, bins=256, range=(0, 256))[0]
    expected = channel.size / 256.0
    chi2 = np.sum((hist - expected) ** 2 / expected)
    return chi2


def calc_psnr(original, encrypted):
    """Peak Signal-to-Noise Ratio. Lower PSNR = better encryption."""
    mse = np.mean((original.astype(float) - encrypted.astype(float)) ** 2)
    if mse == 0:
        return float('inf')
    return 10 * math.log10(255.0 ** 2 / mse)


def calc_ssim_simple(original, encrypted):
    """Simplified SSIM. Closer to 0 = better encryption."""
    o = original.astype(float)
    e = encrypted.astype(float)
    mu_o = np.mean(o)
    mu_e = np.mean(e)
    sigma_o = np.std(o)
    sigma_e = np.std(e)
    sigma_oe = np.mean((o - mu_o) * (e - mu_e))
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2
    ssim = ((2 * mu_o * mu_e + c1) * (2 * sigma_oe + c2)) / \
           ((mu_o ** 2 + mu_e ** 2 + c1) * (sigma_o ** 2 + sigma_e ** 2 + c2))
    return ssim


def calc_image_metrics(original_img, encrypted_img):
    """Calculate all image-specific metrics."""
    orig_flat = original_img.flatten().tolist()
    enc_flat = encrypted_img.flatten().tolist()

    basic = calc_all_metrics(orig_flat, enc_flat)

    channels = ['R', 'G', 'B']
    for c_idx, c_name in enumerate(channels):
        orig_ch = original_img[:, :, c_idx]
        enc_ch = encrypted_img[:, :, c_idx]

        basic[f'Entropy [{c_name}] Original'] = round(
            estimate_shannon_entropy(orig_ch.flatten().tolist()), 6)
        basic[f'Entropy [{c_name}] Encrypted'] = round(
            estimate_shannon_entropy(enc_ch.flatten().tolist()), 6)

        npcr_c, uaci_c = getEachNPCRUACI(orig_ch.flatten().tolist(),
                                           enc_ch.flatten().tolist())
        basic[f'NPCR [{c_name}]'] = round(npcr_c, 6)
        basic[f'UACI [{c_name}]'] = round(uaci_c, 6)

        for direction in ['Horizontal', 'Vertical', 'Diagonal']:
            corr_orig = adjacent_pixel_correlation(orig_ch, direction.lower())
            corr_enc = adjacent_pixel_correlation(enc_ch, direction.lower())
            basic[f'Correlation {direction} [{c_name}] Original'] = round(corr_orig, 6)
            basic[f'Correlation {direction} [{c_name}] Encrypted'] = round(corr_enc, 6)

        chi2 = histogram_uniformity_chi_square(enc_ch)
        basic[f'Chi-Square [{c_name}]'] = round(chi2, 4)

    basic['PSNR (dB)'] = round(calc_psnr(original_img, encrypted_img), 4)
    basic['SSIM'] = round(calc_ssim_simple(
        original_img.astype(float), encrypted_img.astype(float)), 6)

    return basic


# ============================================================
# 3D Quantum Logistic Map
# ============================================================

def quantum_logistic_3d(x0, y0, z0, alpha, beta, num_steps):
    """Generate 3D Quantum Logistic Map chaotic sequence.

    Equations:
        x(n+1) = alpha * x(n) * (1 - x(n)) + beta * y(n)^2
        y(n+1) = alpha * y(n) * (1 - y(n)) + beta * z(n)^2
        z(n+1) = alpha * z(n) * (1 - z(n)) + beta * x(n)^2

    Args:
        x0, y0, z0: initial conditions in (0, 1)
        alpha: control parameter in [3.57, 4.0]
        beta: coupling parameter in [0.0, 0.5]
        num_steps: number of iterations

    Returns:
        chaotic_bytes: np.array of uint8 values (length = num_steps * 3)
        xs, ys, zs: raw float trajectories (length = num_steps + 1)
    """
    TRANSIENT = 500

    # Skip transient iterations
    x, y, z = x0, y0, z0
    for _ in range(TRANSIENT):
        x_new = alpha * x * (1 - x) + beta * y * y
        y_new = alpha * y * (1 - y) + beta * z * z
        z_new = alpha * z * (1 - z) + beta * x * x
        x = max(1e-10, min(1 - 1e-10, x_new))
        y = max(1e-10, min(1 - 1e-10, y_new))
        z = max(1e-10, min(1 - 1e-10, z_new))

    xs = np.empty(num_steps + 1)
    ys = np.empty(num_steps + 1)
    zs = np.empty(num_steps + 1)
    xs[0], ys[0], zs[0] = x, y, z

    chaotic_bytes = np.empty(num_steps * 3, dtype=np.uint8)

    j = 0
    for i in range(num_steps):
        x_new = alpha * xs[i] * (1 - xs[i]) + beta * ys[i] ** 2
        y_new = alpha * ys[i] * (1 - ys[i]) + beta * zs[i] ** 2
        z_new = alpha * zs[i] * (1 - zs[i]) + beta * xs[i] ** 2
        xs[i + 1] = max(1e-10, min(1 - 1e-10, x_new))
        ys[i + 1] = max(1e-10, min(1 - 1e-10, y_new))
        zs[i + 1] = max(1e-10, min(1 - 1e-10, z_new))

        chaotic_bytes[j]     = int((xs[i + 1] * 1e14) % 256)
        chaotic_bytes[j + 1] = int((ys[i + 1] * 1e14) % 256)
        chaotic_bytes[j + 2] = int((zs[i + 1] * 1e14) % 256)
        j += 3

    return chaotic_bytes, xs, ys, zs


# ============================================================
# SHA-256 Key Derivation
# ============================================================

def derive_key(user_key_str, alpha, beta, x0, y0, z0):
    """Derive the long-term Ascon-128 key from the user secret and chaos parameters.

    Process:
        H = SHA-256(user_key | alpha | beta | x0 | y0 | z0)
        ascon_key  = H[0:16]    (128 bits)

    NOTE on the second field:
        The 'ascon_nonce' field below is a DETERMINISTIC derivation kept ONLY
        for test/analysis reproducibility (avalanche, key-sensitivity, differential
        tests). It MUST NOT be used as the AEAD nonce in production encryption.
        Per the Ascon-128 specification, each encryption must use a fresh,
        unique nonce; encrypt_text() and encrypt_image() generate this nonce
        with secrets.token_bytes(16) (a cryptographically secure RNG).

    Returns:
        dict with: ascon_key (16 bytes), ascon_nonce (16 bytes, test-only)
    """
    combined = f"{user_key_str}|{alpha}|{beta}|{x0}|{y0}|{z0}"
    h = hashlib.sha256(combined.encode('utf-8')).digest()

    return {
        'ascon_key': h[0:16],
        'ascon_nonce': h[16:32],
    }


def generate_nonce():
    """Generate a fresh, cryptographically random 128-bit AEAD nonce.

    Must be called exactly once per encryption operation. Reusing a nonce
    under the same key catastrophically breaks Ascon-128 (and every nonce-based
    AEAD).
    """
    return secrets.token_bytes(ASCON_NONCE_LEN)


def _pkcs7_pad(data, block_size=ASCON_RATE):
    """PKCS#7 padding so DNA permutation can process every byte.

    Always appends 1..block_size bytes whose value equals the count, so that
    the decoder can unambiguously strip the padding regardless of original
    length (including exact-multiple inputs, which get a full block of padding).
    """
    pad_len = block_size - (len(data) % block_size)
    return data + bytes([pad_len]) * pad_len


def _pkcs7_unpad(data, block_size=ASCON_RATE):
    """Inverse of _pkcs7_pad. Raises ValueError on malformed padding."""
    if len(data) == 0 or len(data) % block_size != 0:
        raise ValueError("PKCS#7: invalid padded length")
    pad_len = data[-1]
    if pad_len < 1 or pad_len > block_size:
        raise ValueError("PKCS#7: pad length out of range")
    if data[-pad_len:] != bytes([pad_len]) * pad_len:
        raise ValueError("PKCS#7: corrupted padding bytes")
    return data[:-pad_len]


# ============================================================
# Ascon-128 AEAD Implementation
# ============================================================

MASK64 = (1 << 64) - 1


def _rotr64(val, n):
    """64-bit right rotation."""
    return ((val >> n) | (val << (64 - n))) & MASK64


def _ascon_round(state, rc):
    """Single round of Ascon permutation on 5 x 64-bit words.

    Three layers:
    1. pC: constant addition -> state[2] ^= rc
    2. pS: 5-bit S-box substitution (bitsliced)
    3. pL: linear diffusion (rotation + XOR)
    """
    x0, x1, x2, x3, x4 = state

    # --- pC: Add round constant ---
    x2 ^= rc

    # --- pS: Substitution layer (5-bit S-box, algebraic form) ---
    x0 ^= x4
    x4 ^= x3
    x2 ^= x1
    t0 = (~x0 & MASK64) & x1
    t1 = (~x1 & MASK64) & x2
    t2 = (~x2 & MASK64) & x3
    t3 = (~x3 & MASK64) & x4
    t4 = (~x4 & MASK64) & x0
    x0 ^= t1
    x1 ^= t2
    x2 ^= t3
    x3 ^= t4
    x4 ^= t0
    x1 ^= x0
    x0 ^= x4
    x3 ^= x2
    x2 = (~x2) & MASK64

    # --- pL: Linear diffusion layer ---
    x0 ^= _rotr64(x0, 19) ^ _rotr64(x0, 28)
    x1 ^= _rotr64(x1, 61) ^ _rotr64(x1, 39)
    x2 ^= _rotr64(x2, 1)  ^ _rotr64(x2, 6)
    x3 ^= _rotr64(x3, 10) ^ _rotr64(x3, 17)
    x4 ^= _rotr64(x4, 7)  ^ _rotr64(x4, 41)

    state[0] = x0
    state[1] = x1
    state[2] = x2
    state[3] = x3
    state[4] = x4
    return state


def ascon_permutation(state, num_rounds):
    """Apply num_rounds rounds of Ascon permutation.
    Round constants start at index (12 - num_rounds).
    """
    start = 12 - num_rounds
    for i in range(num_rounds):
        _ascon_round(state, ASCON_ROUND_CONSTANTS[start + i])
    return state


def _bytes_to_int(b):
    """Convert bytes to big-endian 64-bit integer."""
    return int.from_bytes(b, byteorder='big')


def _int_to_bytes(val, length):
    """Convert integer to big-endian bytes."""
    return val.to_bytes(length, byteorder='big')


def ascon_encrypt(key, nonce, associated_data, plaintext):
    """Ascon-128 AEAD encryption.

    Args:
        key: 16 bytes
        nonce: 16 bytes
        associated_data: bytes
        plaintext: bytes

    Returns:
        (ciphertext_bytes, tag_16bytes)
    """
    rate = ASCON_RATE  # 8 bytes
    K0 = _bytes_to_int(key[0:8])
    K1 = _bytes_to_int(key[8:16])
    N0 = _bytes_to_int(nonce[0:8])
    N1 = _bytes_to_int(nonce[8:16])

    # --- Initialization ---
    state = [ASCON_IV, K0, K1, N0, N1]
    ascon_permutation(state, ASCON_ROUNDS_A)
    state[3] ^= K0
    state[4] ^= K1

    # --- Process Associated Data ---
    if len(associated_data) > 0:
        ad_padded = associated_data + b'\x80'
        pad_len = rate - (len(ad_padded) % rate)
        if pad_len < rate:
            ad_padded += b'\x00' * pad_len
        for i in range(0, len(ad_padded), rate):
            state[0] ^= _bytes_to_int(ad_padded[i:i + rate])
            ascon_permutation(state, ASCON_ROUNDS_B)
    # Domain separation
    state[4] ^= 1

    # --- Process Plaintext ---
    ciphertext = b''
    num_full_blocks = len(plaintext) // rate

    for i in range(num_full_blocks):
        block = plaintext[i * rate:(i + 1) * rate]
        pt_int = _bytes_to_int(block)
        ct_int = state[0] ^ pt_int
        ciphertext += _int_to_bytes(ct_int, rate)
        state[0] = ct_int
        if i < num_full_blocks - 1 or len(plaintext) % rate != 0:
            ascon_permutation(state, ASCON_ROUNDS_B)

    # Last partial block (or empty plaintext)
    remaining = len(plaintext) % rate
    if remaining > 0:
        if num_full_blocks > 0:
            ascon_permutation(state, ASCON_ROUNDS_B)
        block = plaintext[num_full_blocks * rate:]
        padded = block + b'\x80' + b'\x00' * (rate - remaining - 1)
        pt_int = _bytes_to_int(padded)
        ct_int = state[0] ^ pt_int
        ciphertext += _int_to_bytes(ct_int, rate)[:remaining]
        # Update state with partial block
        partial_ct = ciphertext[num_full_blocks * rate:]
        partial_state = _int_to_bytes(state[0], rate)
        new_state_bytes = partial_ct + partial_state[remaining:]
        state[0] = _bytes_to_int(new_state_bytes)
        state[0] ^= _bytes_to_int(b'\x00' * remaining + b'\x80' + b'\x00' * (rate - remaining - 1))
    elif len(plaintext) > 0:
        # All full blocks, pad the state
        state[0] ^= _bytes_to_int(b'\x80' + b'\x00' * (rate - 1))
    else:
        # Empty plaintext
        state[0] ^= _bytes_to_int(b'\x80' + b'\x00' * (rate - 1))

    # --- Finalization ---
    state[1] ^= K0
    state[2] ^= K1
    ascon_permutation(state, ASCON_ROUNDS_A)
    state[3] ^= K0
    state[4] ^= K1

    tag = _int_to_bytes(state[3], 8) + _int_to_bytes(state[4], 8)

    return ciphertext, tag


def ascon_decrypt(key, nonce, associated_data, ciphertext, tag):
    """Ascon-128 AEAD decryption with authentication verification.

    Args:
        key: 16 bytes
        nonce: 16 bytes
        associated_data: bytes
        ciphertext: bytes
        tag: 16 bytes (expected)

    Returns:
        (plaintext_bytes, verified_bool)
    """
    rate = ASCON_RATE
    K0 = _bytes_to_int(key[0:8])
    K1 = _bytes_to_int(key[8:16])
    N0 = _bytes_to_int(nonce[0:8])
    N1 = _bytes_to_int(nonce[8:16])

    # --- Initialization ---
    state = [ASCON_IV, K0, K1, N0, N1]
    ascon_permutation(state, ASCON_ROUNDS_A)
    state[3] ^= K0
    state[4] ^= K1

    # --- Process Associated Data ---
    if len(associated_data) > 0:
        ad_padded = associated_data + b'\x80'
        pad_len = rate - (len(ad_padded) % rate)
        if pad_len < rate:
            ad_padded += b'\x00' * pad_len
        for i in range(0, len(ad_padded), rate):
            state[0] ^= _bytes_to_int(ad_padded[i:i + rate])
            ascon_permutation(state, ASCON_ROUNDS_B)
    state[4] ^= 1

    # --- Process Ciphertext ---
    plaintext = b''
    num_full_blocks = len(ciphertext) // rate

    for i in range(num_full_blocks):
        block = ciphertext[i * rate:(i + 1) * rate]
        ct_int = _bytes_to_int(block)
        pt_int = state[0] ^ ct_int
        plaintext += _int_to_bytes(pt_int, rate)
        state[0] = ct_int
        if i < num_full_blocks - 1 or len(ciphertext) % rate != 0:
            ascon_permutation(state, ASCON_ROUNDS_B)

    # Last partial block
    remaining = len(ciphertext) % rate
    if remaining > 0:
        if num_full_blocks > 0:
            ascon_permutation(state, ASCON_ROUNDS_B)
        block = ciphertext[num_full_blocks * rate:]
        ct_padded = block + _int_to_bytes(state[0], rate)[remaining:]
        ct_int = _bytes_to_int(ct_padded)
        pt_int = state[0] ^ ct_int
        plaintext += _int_to_bytes(pt_int, rate)[:remaining]
        # Update state
        state[0] = _bytes_to_int(block + _int_to_bytes(state[0], rate)[remaining:])
        state[0] ^= _bytes_to_int(b'\x00' * remaining + b'\x80' + b'\x00' * (rate - remaining - 1))
    elif len(ciphertext) > 0:
        state[0] ^= _bytes_to_int(b'\x80' + b'\x00' * (rate - 1))
    else:
        state[0] ^= _bytes_to_int(b'\x80' + b'\x00' * (rate - 1))

    # --- Finalization ---
    state[1] ^= K0
    state[2] ^= K1
    ascon_permutation(state, ASCON_ROUNDS_A)
    state[3] ^= K0
    state[4] ^= K1

    computed_tag = _int_to_bytes(state[3], 8) + _int_to_bytes(state[4], 8)
    verified = (computed_tag == tag)

    return plaintext, verified


# ============================================================
# DNA Dynamic Permutation Functions
# ============================================================

def bytes_to_dna(block, rule):
    """Convert byte block to DNA bases (4 bases per byte)."""
    block_len = len(block)
    dna_len = block_len * 4
    dna = numpy.zeros(dna_len, dtype=numpy.int8)
    encode = DNA_ENCODE[rule]
    for i in range(block_len):
        byte_val = int(block[i]) & 0xFF
        dna[i * 4] = encode[(byte_val >> 6) & 0x3]
        dna[i * 4 + 1] = encode[(byte_val >> 4) & 0x3]
        dna[i * 4 + 2] = encode[(byte_val >> 2) & 0x3]
        dna[i * 4 + 3] = encode[byte_val & 0x3]
    return dna


def dna_to_bytes(dna, rule):
    """Convert DNA bases to bytes (4 bases per byte)."""
    decode = DNA_DECODE[rule]
    block_len = len(dna) // 4
    block = numpy.zeros(block_len, dtype=int)
    for i in range(block_len):
        b = 0
        b |= int(decode[dna[i * 4]]) << 6
        b |= int(decode[dna[i * 4 + 1]]) << 4
        b |= int(decode[dna[i * 4 + 2]]) << 2
        b |= int(decode[dna[i * 4 + 3]])
        block[i] = b
    return block


def generate_dna_permutation(seed_values, length):
    """Fisher-Yates shuffle seeded by chaotic values."""
    perm = numpy.arange(length)
    n = len(seed_values)
    for i in range(length - 1, 0, -1):
        j = (int(seed_values[i % n]) * (i + 1)) // 256
        j = j % (i + 1)
        perm[i], perm[j] = perm[j], perm[i]
    return perm


def dna_dynamic_permute_block(block_bytes, round_idx, chaotic_key):
    """DNA-based Dynamic Permutation on a byte block.

    7-step pipeline:
    1. Select DNA encoding rule from chaotic key
    2. Encode bytes to DNA bases
    3. Apply Watson-Crick complement (conditional)
    4. Fisher-Yates shuffle
    5. Two-point crossover
    6. XOR with DNA-encoded key
    7. Decode DNA bases to bytes
    """
    block_len = len(block_bytes)
    dna_len = block_len * 4
    key_len = len(chaotic_key)

    # Step 1: Rule selection
    rule = int(chaotic_key[round_idx % key_len]) % 8

    # Step 2: Encode to DNA
    dna = bytes_to_dna(block_bytes, rule)

    # Step 3: Complement (conditional)
    if int(chaotic_key[(round_idx + 1) % key_len]) % 2 == 1:
        dna = DNA_COMPLEMENT[dna]

    # Step 4: Fisher-Yates shuffle
    seed_start = (round_idx * 4) % key_len
    seed_vals = numpy.zeros(dna_len, dtype=int)
    for i in range(dna_len):
        seed_vals[i] = int(chaotic_key[(seed_start + i) % key_len])
    perm = generate_dna_permutation(seed_vals, dna_len)
    dna_permuted = numpy.zeros(dna_len, dtype=numpy.int8)
    for i in range(dna_len):
        dna_permuted[perm[i]] = dna[i]

    # Step 5: Two-point crossover
    half = dna_len // 2
    cp = int(chaotic_key[(round_idx + 3) % key_len]) % max(1, half)
    for i in range(cp, half):
        dna_permuted[i], dna_permuted[i + half] = dna_permuted[i + half], dna_permuted[i]

    # Step 6: XOR with key DNA
    key_start = round_idx % key_len
    key_block = numpy.zeros(block_len, dtype=numpy.uint8)
    for i in range(block_len):
        key_block[i] = chaotic_key[(key_start + i) % key_len]
    key_dna = bytes_to_dna(key_block, rule)
    for i in range(dna_len):
        dna_permuted[i] = dna_permuted[i] ^ key_dna[i]

    # Step 7: Decode to bytes
    z = dna_to_bytes(dna_permuted, rule)
    return z


def dna_inverse_permute_block(block_bytes, round_idx, chaotic_key):
    """Inverse of dna_dynamic_permute_block.
    Steps reversed: encode -> undo XOR -> undo crossover -> undo shuffle -> undo complement -> decode
    """
    block_len = len(block_bytes)
    dna_len = block_len * 4
    key_len = len(chaotic_key)

    rule = int(chaotic_key[round_idx % key_len]) % 8

    # Step 1: Encode to DNA (enter DNA domain)
    dna = bytes_to_dna(block_bytes, rule)

    # Step 2: Reverse XOR with key DNA (XOR is self-inverse)
    key_start = round_idx % key_len
    key_block = numpy.zeros(block_len, dtype=numpy.uint8)
    for i in range(block_len):
        key_block[i] = chaotic_key[(key_start + i) % key_len]
    key_dna = bytes_to_dna(key_block, rule)
    for i in range(dna_len):
        dna[i] = dna[i] ^ key_dna[i]

    # Step 3: Reverse crossover (swap is self-inverse)
    half = dna_len // 2
    cp = int(chaotic_key[(round_idx + 3) % key_len]) % max(1, half)
    for i in range(cp, half):
        dna[i], dna[i + half] = dna[i + half], dna[i]

    # Step 4: Inverse Fisher-Yates shuffle
    seed_start = (round_idx * 4) % key_len
    seed_vals = numpy.zeros(dna_len, dtype=int)
    for i in range(dna_len):
        seed_vals[i] = int(chaotic_key[(seed_start + i) % key_len])
    perm = generate_dna_permutation(seed_vals, dna_len)
    dna_unshuffled = numpy.zeros(dna_len, dtype=numpy.int8)
    for i in range(dna_len):
        dna_unshuffled[i] = dna[perm[i]]
    dna = dna_unshuffled

    # Step 5: Reverse complement (complement is self-inverse)
    if int(chaotic_key[(round_idx + 1) % key_len]) % 2 == 1:
        dna = DNA_COMPLEMENT[dna]

    # Step 6: Decode from DNA back to bytes
    z = dna_to_bytes(dna, rule)
    return z


# ============================================================
# Utility Functions
# ============================================================

def pad_bytes(data, block_size):
    """Pad bytes to multiple of block_size using PKCS7-like padding."""
    remainder = len(data) % block_size
    if remainder == 0:
        return data
    pad_len = block_size - remainder
    return data + bytes([pad_len] * pad_len)


def divide_chunks(l, n):
    for i in range(0, len(l), n):
        yield l[i:i + n]


def image_to_bytes(img_array):
    """Convert image numpy array (H,W,3) to bytes with 4-byte header."""
    h, w, c = img_array.shape
    header = bytes([h >> 8, h & 0xFF, w >> 8, w & 0xFF])
    flat = img_array.flatten().tobytes()
    return header + flat, h, w


def bytes_to_image(byte_data, h, w):
    """Convert bytes back to image numpy array (H,W,3)."""
    pixel_data = byte_data[4:]  # skip 4-byte header
    total_pixels = h * w * 3
    pixel_data = pixel_data[:total_pixels]
    arr = np.frombuffer(pixel_data, dtype=np.uint8).copy().reshape((h, w, 3))
    return arr


# ============================================================
# Combined Cipher Pipeline
# ============================================================

def encrypt_text(plaintext_str, user_key, alpha, beta, x0, y0, z0,
                 num_steps, method='ascon_dna', progress_callback=None):
    """Quantum-Ascon-DNA text encryption.

    Methods:
        'ascon_dna': Quantum Map -> DNA pre-process -> Ascon-128 AEAD
        'ascon_standard': Quantum Map -> Ascon-128 AEAD (no DNA)

    Returns:
        dict with: ciphertext (bytes), ciphertext_list (list of int),
                   tag (16 bytes), elapsed, throughput, quantum_data
    """
    t1 = time.time_ns()

    plaintext_bytes = plaintext_str.encode('utf-8')

    # Step 1: Derive long-term Ascon key from user secret and chaos parameters
    kd = derive_key(user_key, alpha, beta, x0, y0, z0)
    ascon_key = kd['ascon_key']

    # Step 1b: Generate a fresh per-message AEAD nonce (REQUIRED for Ascon-128).
    # The nonce is returned to the caller so it can be transmitted alongside
    # the ciphertext and supplied to decrypt_text().
    ascon_nonce = generate_nonce()

    # Step 2: Generate quantum chaotic sequence
    chaotic_bytes, xs, ys, zs = quantum_logistic_3d(x0, y0, z0, alpha, beta, num_steps)

    # Step 3: DNA pre-processing (if ascon_dna method).
    # The plaintext is PKCS#7-padded to a multiple of ASCON_RATE so that every
    # byte (including the previous partial-block tail) flows through the DNA
    # Dynamic Permutation. The padding is stripped after decryption.
    if method == 'ascon_dna':
        rate = ASCON_RATE
        padded_plaintext = _pkcs7_pad(plaintext_bytes, rate)
        dna_processed = bytearray()
        num_full = len(padded_plaintext) // rate
        for idx in range(num_full):
            if progress_callback:
                progress_callback(idx, num_full)
            start = idx * rate
            block = padded_plaintext[start:start + rate]
            block_arr = numpy.frombuffer(block, dtype=numpy.uint8).copy()
            permuted = dna_dynamic_permute_block(block_arr, idx, chaotic_bytes)
            dna_processed.extend(bytes([int(v) & 0xFF for v in permuted]))
        data_to_encrypt = bytes(dna_processed)
    else:
        data_to_encrypt = plaintext_bytes

    # Step 4: Ascon-128 AEAD encrypt
    ciphertext, tag = ascon_encrypt(ascon_key, ascon_nonce, b'', data_to_encrypt)

    time_ns = time.time_ns()
    elapsed = (time_ns - t1) / 1e9
    total_bytes = len(plaintext_bytes)
    throughput = (total_bytes / elapsed) / 1024 if elapsed > 0 else 0

    return {
        'ciphertext': ciphertext,
        'ciphertext_list': list(ciphertext),
        'tag': tag,
        'nonce': ascon_nonce,
        'elapsed': elapsed,
        'throughput': throughput,
        'method': method,
        'quantum_data': {'xs': xs, 'ys': ys, 'zs': zs, 'chaotic_bytes': chaotic_bytes},
    }


def decrypt_text(ciphertext, tag, nonce, user_key, alpha, beta, x0, y0, z0,
                 num_steps, method='ascon_dna', progress_callback=None):
    """Quantum-Ascon-DNA text decryption with authentication.

    Args:
        nonce: 16-byte per-message nonce that was produced by encrypt_text()
               and transmitted alongside the ciphertext/tag.

    Returns:
        dict with: plaintext_str, plaintext_list, verified (bool), elapsed
    """
    t1 = time.time_ns()

    # Derive long-term Ascon key (nonce comes from the caller, not from SHA-256)
    kd = derive_key(user_key, alpha, beta, x0, y0, z0)
    ascon_key = kd['ascon_key']
    ascon_nonce = nonce

    # Generate same quantum sequence
    chaotic_bytes, _, _, _ = quantum_logistic_3d(x0, y0, z0, alpha, beta, num_steps)

    # Ascon-128 AEAD decrypt
    decrypted_bytes, verified = ascon_decrypt(ascon_key, ascon_nonce, b'', ciphertext, tag)

    if not verified:
        time_ns = time.time_ns()
        elapsed = (time_ns - t1) / 1e9
        return {
            'plaintext_str': '',
            'plaintext_list': [],
            'verified': False,
            'elapsed': elapsed,
        }

    # Reverse DNA pre-processing (if ascon_dna method).
    # Every block was DNA-permuted after PKCS#7 padding at encrypt time, so
    # invert every block and then strip the trailing PKCS#7 padding.
    if method == 'ascon_dna':
        rate = ASCON_RATE
        original = bytearray()
        num_full = len(decrypted_bytes) // rate
        for idx in range(num_full):
            if progress_callback:
                progress_callback(idx, num_full)
            start = idx * rate
            block = decrypted_bytes[start:start + rate]
            block_arr = numpy.frombuffer(block, dtype=numpy.uint8).copy()
            inv_permuted = dna_inverse_permute_block(block_arr, idx, chaotic_bytes)
            original.extend(bytes([int(v) & 0xFF for v in inv_permuted]))
        try:
            unpadded = _pkcs7_unpad(bytes(original), rate)
        except ValueError:
            # Authentication already passed; corrupt padding here would indicate
            # an internal pipeline mismatch rather than tampering. Fall back to
            # the raw inverse-permuted bytes so the caller sees the issue.
            unpadded = bytes(original)
        plaintext_str = unpadded.decode('utf-8', errors='replace')
    else:
        plaintext_str = decrypted_bytes.decode('utf-8', errors='replace')

    time_ns = time.time_ns()
    elapsed = (time_ns - t1) / 1e9

    return {
        'plaintext_str': plaintext_str,
        'plaintext_list': list(decrypted_bytes),
        'verified': verified,
        'elapsed': elapsed,
    }


def encrypt_image(img_array, user_key, alpha, beta, x0, y0, z0,
                  num_steps, method='ascon_dna', progress_callback=None):
    """Quantum-Ascon-DNA image encryption."""
    t1 = time.time_ns()

    flat_data, h, w = image_to_bytes(img_array)

    # Key derivation (long-term key only)
    kd = derive_key(user_key, alpha, beta, x0, y0, z0)
    ascon_key = kd['ascon_key']

    # Fresh per-message AEAD nonce, returned to the caller
    ascon_nonce = generate_nonce()

    # Generate quantum chaotic sequence
    chaotic_bytes, xs, ys, zs = quantum_logistic_3d(x0, y0, z0, alpha, beta, num_steps)

    # DNA pre-processing with PKCS#7 padding so every byte (including a partial
    # tail block) flows through the DNA Dynamic Permutation.
    if method == 'ascon_dna':
        rate = ASCON_RATE
        padded_flat = _pkcs7_pad(bytes(flat_data), rate)
        dna_processed = bytearray()
        num_full = len(padded_flat) // rate
        for idx in range(num_full):
            if progress_callback:
                progress_callback(idx, num_full)
            start = idx * rate
            block = padded_flat[start:start + rate]
            block_arr = numpy.frombuffer(block, dtype=numpy.uint8).copy()
            permuted = dna_dynamic_permute_block(block_arr, idx, chaotic_bytes)
            dna_processed.extend(bytes([int(v) & 0xFF for v in permuted]))
        data_to_encrypt = bytes(dna_processed)
    else:
        data_to_encrypt = flat_data

    # Ascon-128 AEAD encrypt
    ciphertext, tag = ascon_encrypt(ascon_key, ascon_nonce, b'', data_to_encrypt)

    time_ns = time.time_ns()
    elapsed = (time_ns - t1) / 1e9
    throughput = (len(flat_data) / elapsed) / 1024 if elapsed > 0 else 0

    return {
        'ciphertext': ciphertext,
        'ciphertext_list': list(ciphertext),
        'tag': tag,
        'nonce': ascon_nonce,
        'h': h,
        'w': w,
        'elapsed': elapsed,
        'throughput': throughput,
        'method': method,
        'quantum_data': {'xs': xs, 'ys': ys, 'zs': zs, 'chaotic_bytes': chaotic_bytes},
    }


def decrypt_image(ciphertext, tag, nonce, h, w, user_key, alpha, beta, x0, y0, z0,
                  num_steps, method='ascon_dna', progress_callback=None):
    """Quantum-Ascon-DNA image decryption with authentication.

    Args:
        nonce: 16-byte per-message nonce that was produced by encrypt_image().
    """
    t1 = time.time_ns()

    # Derive long-term Ascon key (nonce comes from the caller)
    kd = derive_key(user_key, alpha, beta, x0, y0, z0)
    ascon_key = kd['ascon_key']
    ascon_nonce = nonce

    # Generate same quantum sequence
    chaotic_bytes, _, _, _ = quantum_logistic_3d(x0, y0, z0, alpha, beta, num_steps)

    # Ascon-128 AEAD decrypt
    decrypted_bytes, verified = ascon_decrypt(ascon_key, ascon_nonce, b'', ciphertext, tag)

    if not verified:
        time_ns = time.time_ns()
        elapsed = (time_ns - t1) / 1e9
        return {
            'image': None,
            'verified': False,
            'elapsed': elapsed,
        }

    # Reverse DNA pre-processing then strip PKCS#7 padding.
    if method == 'ascon_dna':
        rate = ASCON_RATE
        original = bytearray()
        num_full = len(decrypted_bytes) // rate
        for idx in range(num_full):
            if progress_callback:
                progress_callback(idx, num_full)
            start = idx * rate
            block = decrypted_bytes[start:start + rate]
            block_arr = numpy.frombuffer(block, dtype=numpy.uint8).copy()
            inv_permuted = dna_inverse_permute_block(block_arr, idx, chaotic_bytes)
            original.extend(bytes([int(v) & 0xFF for v in inv_permuted]))
        try:
            flat_data = _pkcs7_unpad(bytes(original), rate)
        except ValueError:
            flat_data = bytes(original)
    else:
        flat_data = decrypted_bytes

    img_array = bytes_to_image(flat_data, h, w)

    time_ns = time.time_ns()
    elapsed = (time_ns - t1) / 1e9

    return {
        'image': img_array,
        'verified': verified,
        'elapsed': elapsed,
    }


# ============================================================
# Attack Resistance Metrics
# ============================================================

def _encrypt_for_analysis(data_bytes, user_key, alpha, beta, x0, y0, z0,
                          num_steps, method, fixed_nonce):
    """Run the QAD pipeline with a caller-supplied nonce so two encryptions
    in an analysis loop differ only in the variable under test (perturbed
    key or perturbed plaintext)."""
    kd = derive_key(user_key, alpha, beta, x0, y0, z0)
    ascon_key = kd['ascon_key']
    chaotic_bytes, _, _, _ = quantum_logistic_3d(x0, y0, z0, alpha, beta, num_steps)
    ct, tag = _qad_encrypt_with_fixed_nonce(
        data_bytes, ascon_key, fixed_nonce, chaotic_bytes, method)
    return ct, tag


def key_sensitivity_analysis(data, user_key, alpha, beta, x0, y0, z0,
                             num_steps, method='ascon_dna', is_image=False, num_tests=5):
    """Key Sensitivity Test: tiny perturbation in quantum map initial conditions.

    Uses a fixed deterministic test nonce for every encryption in the analysis
    loop, so observed ciphertext differences are attributable purely to the
    key/chaos-parameter perturbation, not to per-message random nonces.
    """
    if is_image:
        flat_data, _h, _w = image_to_bytes(data)
        data_bytes = bytes(flat_data)
    else:
        data_bytes = data.encode('utf-8') if isinstance(data, str) else bytes(data)

    # Fixed test nonce derived from the unperturbed key only.
    kd_base = derive_key(user_key, alpha, beta, x0, y0, z0)
    test_nonce = kd_base['ascon_nonce']

    base_ct, _ = _encrypt_for_analysis(data_bytes, user_key, alpha, beta, x0, y0, z0,
                                       num_steps, method, test_nonce)

    perturbations = [1e-15, -1e-15, 1e-14, -1e-14, 1e-13]
    results = []
    for t in range(min(num_tests, len(perturbations))):
        mod_x0 = max(0.01, min(0.99, x0 + perturbations[t]))
        mod_ct, _ = _encrypt_for_analysis(data_bytes, user_key, alpha, beta,
                                          mod_x0, y0, z0, num_steps, method, test_nonce)

        min_len = min(len(base_ct), len(mod_ct))
        A = [int(v) % 256 for v in base_ct[:min_len]]
        B = [int(v) % 256 for v in mod_ct[:min_len]]
        npcr, uaci = getEachNPCRUACI(A, B)
        hd = hamming_distance(A, B)
        results.append({'npcr': npcr, 'uaci': uaci, 'hamming': hd,
                        'test': f'x0 perturbation {perturbations[t]:.0e}'})

    avg_npcr = float(np.mean([r['npcr'] for r in results]))
    avg_uaci = float(np.mean([r['uaci'] for r in results]))
    avg_hd = float(np.mean([r['hamming'] for r in results]))
    return {
        'Avg NPCR (Key Sensitivity)': round(avg_npcr, 6),
        'Avg UACI (Key Sensitivity)': round(avg_uaci, 6),
        'Avg Hamming (Key Sensitivity)': round(avg_hd, 6),
        'details': results,
    }


def differential_attack_resistance(data, user_key, alpha, beta, x0, y0, z0,
                                   num_steps, method='ascon_dna', is_image=False, num_tests=5):
    """Differential Attack Test: change 1 byte/pixel in plaintext.

    Uses a fixed deterministic test nonce for every encryption so observed
    ciphertext differences are attributable purely to the plaintext flip.
    """
    if is_image:
        flat_data, _h, _w = image_to_bytes(data)
        base_data_bytes = bytes(flat_data)
    else:
        base_data_bytes = data.encode('utf-8') if isinstance(data, str) else bytes(data)

    kd_base = derive_key(user_key, alpha, beta, x0, y0, z0)
    test_nonce = kd_base['ascon_nonce']

    base_ct, _ = _encrypt_for_analysis(base_data_bytes, user_key, alpha, beta,
                                       x0, y0, z0, num_steps, method, test_nonce)

    results = []
    for t in range(num_tests):
        if is_image:
            mod_data = data.copy()
            h, w, c = mod_data.shape
            py = (t * 13 + 7) % h
            px = (t * 17 + 3) % w
            pc = t % 3
            mod_data[py, px, pc] = (int(mod_data[py, px, pc]) + 1) % 256
            mod_flat, _h2, _w2 = image_to_bytes(mod_data)
            mod_bytes = bytes(mod_flat)
        else:
            text_list = list(data) if isinstance(data, str) else list(data.decode('utf-8'))
            pos = (t * 11 + 5) % len(text_list)
            c = text_list[pos]
            text_list[pos] = chr((ord(c) + 1) % 128) if ord(c) < 127 else chr(ord(c) - 1)
            mod_bytes = ''.join(text_list).encode('utf-8')

        mod_ct, _ = _encrypt_for_analysis(mod_bytes, user_key, alpha, beta,
                                          x0, y0, z0, num_steps, method, test_nonce)

        min_len = min(len(base_ct), len(mod_ct))
        A = [int(v) % 256 for v in base_ct[:min_len]]
        B = [int(v) % 256 for v in mod_ct[:min_len]]
        npcr, uaci = getEachNPCRUACI(A, B)
        hd = hamming_distance(A, B)
        results.append({'npcr': npcr, 'uaci': uaci, 'hamming': hd})

    avg_npcr = float(np.mean([r['npcr'] for r in results]))
    avg_uaci = float(np.mean([r['uaci'] for r in results]))
    avg_hd = float(np.mean([r['hamming'] for r in results]))
    return {
        'Avg NPCR (Differential)': round(avg_npcr, 6),
        'Avg UACI (Differential)': round(avg_uaci, 6),
        'Avg Hamming (Differential)': round(avg_hd, 6),
        'details': results,
    }


def _qad_encrypt_with_fixed_nonce(plaintext_bytes, ascon_key, ascon_nonce,
                                  chaotic_bytes, method='ascon_dna'):
    """Internal helper: run the full QAD encryption pipeline with caller-supplied
    key, nonce, and chaotic sequence. Used by test/analysis functions that need
    deterministic, reproducible encryption (avalanche, differential, etc.).

    Returns (ciphertext, tag).
    """
    if method == 'ascon_dna':
        rate = ASCON_RATE
        padded = _pkcs7_pad(plaintext_bytes, rate)
        dna_processed = bytearray()
        num_full = len(padded) // rate
        for idx in range(num_full):
            start = idx * rate
            block = padded[start:start + rate]
            block_arr = numpy.frombuffer(block, dtype=numpy.uint8).copy()
            permuted = dna_dynamic_permute_block(block_arr, idx, chaotic_bytes)
            dna_processed.extend(bytes([int(v) & 0xFF for v in permuted]))
        data_to_encrypt = bytes(dna_processed)
    else:
        data_to_encrypt = plaintext_bytes
    return ascon_encrypt(ascon_key, ascon_nonce, b'', data_to_encrypt)


def avalanche_effect_test(user_key, alpha, beta, x0, y0, z0, num_steps,
                          method='ascon_dna', plaintext_size=256, trials=128):
    """Avalanche Effect Test (full QAD pipeline, multi-block, bit-level).

    Measures bit-level diffusion under two adversary models:
        - Plaintext avalanche: flip 1 plaintext bit -> measure ciphertext+tag diff
        - Key avalanche:       flip 1 derived-key bit -> measure ciphertext+tag diff

    For a properly-diffusing cipher, both averages should converge to ~50% of
    output bits changed. A correctly-implemented authenticated cipher with a
    multi-block plaintext yields an avalanche near 50% because every block
    propagates state through 6 rounds of the Ascon permutation, and the 12-round
    finalization mixes the result into the 128-bit tag.

    The previous implementation used a single 8-byte block and bypassed the DNA
    pre-processing, which artificially produced a 1.56% reading; that figure
    reflected only the rate-XOR boundary of one Ascon block, not the diffusion
    of the QAD construction as a whole. This rewrite tests the full pipeline
    over `plaintext_size` bytes across `trials` random bit positions.

    Args:
        plaintext_size: bytes of test plaintext (default 256 -> 32 Ascon blocks)
        trials: number of random bit positions probed for each mode (default 128)

    Returns:
        dict with plaintext-mode and key-mode statistics, and the raw bit-count
        lists used to verify them.
    """
    # Derive key and a fixed test nonce so the experiment is reproducible.
    kd = derive_key(user_key, alpha, beta, x0, y0, z0)
    ascon_key = kd['ascon_key']
    # Deterministic test nonce: a function of the key derivation only, used
    # because both encryptions in each trial must share the same nonce.
    test_nonce = kd['ascon_nonce']

    # Build chaotic sequence once; both base and bit-flipped encryptions reuse it.
    chaotic_bytes, _, _, _ = quantum_logistic_3d(x0, y0, z0, alpha, beta, num_steps)

    # Reproducible test plaintext (large enough to span multiple Ascon blocks).
    rng = np.random.default_rng(seed=0xA5C0)
    base_plaintext = bytes(rng.integers(0, 256, size=plaintext_size, dtype=np.uint8))

    base_cipher, base_tag = _qad_encrypt_with_fixed_nonce(
        base_plaintext, ascon_key, test_nonce, chaotic_bytes, method)
    base_out = base_cipher + base_tag
    out_bit_len = len(base_out) * 8

    # Pick `trials` random bit positions for plaintext avalanche.
    rng_pt = np.random.default_rng(seed=0xBEEF)
    pt_bit_positions = rng_pt.integers(0, plaintext_size * 8, size=trials)

    pt_bit_changes = []
    for bit_pos in pt_bit_positions:
        byte_idx, bit_idx = int(bit_pos) // 8, int(bit_pos) % 8
        mod = bytearray(base_plaintext)
        mod[byte_idx] ^= (1 << bit_idx)
        mod_cipher, mod_tag = _qad_encrypt_with_fixed_nonce(
            bytes(mod), ascon_key, test_nonce, chaotic_bytes, method)
        mod_out = mod_cipher + mod_tag
        diff_bits = 0
        for a, b in zip(base_out, mod_out):
            diff_bits += bin(a ^ b).count('1')
        pt_bit_changes.append(diff_bits)

    # Key avalanche: flip bits in the derived Ascon key (not the user string).
    rng_k = np.random.default_rng(seed=0xCAFE)
    key_bit_positions = rng_k.integers(0, 128, size=trials)
    key_bit_changes = []
    for bit_pos in key_bit_positions:
        byte_idx, bit_idx = int(bit_pos) // 8, int(bit_pos) % 8
        mod_key = bytearray(ascon_key)
        mod_key[byte_idx] ^= (1 << bit_idx)
        mod_cipher, mod_tag = _qad_encrypt_with_fixed_nonce(
            base_plaintext, bytes(mod_key), test_nonce, chaotic_bytes, method)
        mod_out = mod_cipher + mod_tag
        diff_bits = 0
        for a, b in zip(base_out, mod_out):
            diff_bits += bin(a ^ b).count('1')
        key_bit_changes.append(diff_bits)

    pt_avg = float(np.mean(pt_bit_changes))
    key_avg = float(np.mean(key_bit_changes))

    return {
        # Plaintext-avalanche statistics
        'PT Avalanche (%)': round((pt_avg / out_bit_len) * 100, 4),
        'PT Avg Bits Changed': round(pt_avg, 2),
        'PT Min Bits Changed': int(np.min(pt_bit_changes)),
        'PT Max Bits Changed': int(np.max(pt_bit_changes)),
        # Key-avalanche statistics
        'Key Avalanche (%)': round((key_avg / out_bit_len) * 100, 4),
        'Key Avg Bits Changed': round(key_avg, 2),
        'Key Min Bits Changed': int(np.min(key_bit_changes)),
        'Key Max Bits Changed': int(np.max(key_bit_changes)),
        # Test configuration
        'Output Bit Length': out_bit_len,
        'Trials': trials,
        'Plaintext Size (B)': plaintext_size,
        # Raw data for verification
        'pt_bit_changes': pt_bit_changes,
        'key_bit_changes': key_bit_changes,
        # Backwards-compat aggregate keys (point at plaintext-avalanche numbers,
        # which is what the original test was actually measuring).
        'Avg Bits Changed': round(pt_avg, 2),
        'Min Bits Changed': int(np.min(pt_bit_changes)),
        'Max Bits Changed': int(np.max(pt_bit_changes)),
        'Avalanche (%)': round((pt_avg / out_bit_len) * 100, 4),
        'bit_changes': pt_bit_changes,
    }


def frequency_test(data_bytes):
    """NIST Frequency (Monobit) Test. p-value > 0.01 = PASS."""
    bits = []
    for b in data_bytes:
        val = int(b) % 256
        for bit in range(8):
            bits.append((val >> bit) & 1)

    n = len(bits)
    if n == 0:
        return {'p_value': 0.0, 'result': 'FAIL', 'S_obs': 0}

    s = sum(2 * b - 1 for b in bits)
    s_obs = abs(s) / math.sqrt(n)
    p_value = math.erfc(s_obs / math.sqrt(2))

    return {
        'p_value': round(p_value, 6),
        'result': 'PASS' if p_value > 0.01 else 'FAIL',
        'S_obs': round(s_obs, 6),
    }


def runs_test(data_bytes):
    """NIST Runs Test. p-value > 0.01 = PASS."""
    bits = []
    for b in data_bytes:
        val = int(b) % 256
        for bit in range(8):
            bits.append((val >> bit) & 1)

    n = len(bits)
    if n < 10:
        return {'p_value': 0.0, 'result': 'FAIL', 'V_obs': 0, 'pi': 0}

    ones = sum(bits)
    pi = ones / n

    if abs(pi - 0.5) >= (2.0 / math.sqrt(n)):
        return {'p_value': 0.0, 'result': 'FAIL', 'V_obs': 0, 'pi': round(pi, 6)}

    v_obs = 1
    for i in range(n - 1):
        if bits[i] != bits[i + 1]:
            v_obs += 1

    num = abs(v_obs - 2 * n * pi * (1 - pi))
    den = 2 * math.sqrt(2 * n) * pi * (1 - pi)
    if den == 0:
        return {'p_value': 0.0, 'result': 'FAIL', 'V_obs': v_obs, 'pi': round(pi, 6)}

    p_value = math.erfc(num / den)

    return {
        'p_value': round(p_value, 6),
        'result': 'PASS' if p_value > 0.01 else 'FAIL',
        'V_obs': v_obs,
        'pi': round(pi, 6),
    }


def serial_correlation_test(data_bytes, lag=1):
    """Serial Correlation: correlation between consecutive bytes. Ideal = 0.0."""
    vals = [int(b) % 256 for b in data_bytes]
    n = len(vals)
    if n <= lag:
        return {'correlation': 0.0}

    x = np.array(vals[:n - lag], dtype=float)
    y = np.array(vals[lag:n], dtype=float)

    if np.std(x) == 0 or np.std(y) == 0:
        return {'Serial Correlation (lag=1)': 0.0}

    corr, _ = pearsonr(x, y)
    return {f'Serial Correlation (lag={lag})': round(corr, 6)}


def information_entropy_per_block(data_bytes, block_size=8):
    """Calculate entropy per block to check local randomness."""
    blocks = list(divide_chunks(list(data_bytes), block_size))
    entropies = []
    for block in blocks:
        if len(block) == block_size:
            e = estimate_shannon_entropy(block)
            entropies.append(e)

    if not entropies:
        return {'Avg Block Entropy': 0.0, 'Min Block Entropy': 0.0,
                'Max Block Entropy': 0.0, 'Std Block Entropy': 0.0}

    return {
        'Avg Block Entropy': round(np.mean(entropies), 4),
        'Min Block Entropy': round(np.min(entropies), 4),
        'Max Block Entropy': round(np.max(entropies), 4),
        'Std Block Entropy': round(np.std(entropies), 4),
    }


def known_plaintext_resistance(user_key, alpha, beta, x0, y0, z0,
                               num_steps, method='ascon_dna', num_blocks=10):
    """Known-Plaintext Attack Resistance: encrypt identical blocks, check uniqueness."""
    identical_text = 'A' * (8 * num_blocks)
    enc = encrypt_text(identical_text, user_key, alpha, beta, x0, y0, z0, num_steps, method)
    cipher = enc['ciphertext_list']

    blocks = list(divide_chunks(cipher, 8))
    unique_blocks = set()
    for block in blocks:
        if len(block) == 8:
            unique_blocks.add(tuple(int(v) for v in block))

    total = len([b for b in blocks if len(b) == 8])
    unique = len(unique_blocks)

    return {
        'Total Identical Plaintext Blocks': total,
        'Unique Ciphertext Blocks': unique,
        'All Different': unique == total,
        'Uniqueness Ratio': round(unique / total, 6) if total > 0 else 0,
    }


def calc_key_space():
    """Calculate theoretical key space of the cipher system."""
    return {
        'Ascon Key (128-bit)': '2^128 = {:.2e}'.format(2**128),
        'Ascon Nonce (128-bit)': '2^128',
        'SHA-256 Derivation': '2^256 hash space',
        'Quantum Map x0 (64-bit float)': '2^64',
        'Quantum Map y0 (64-bit float)': '2^64',
        'Quantum Map z0 (64-bit float)': '2^64',
        'Quantum Map alpha (64-bit float)': '2^64',
        'Quantum Map beta (64-bit float)': '2^64',
        'Total Quantum Space': '5 x 64-bit = 2^320',
        'DNA Rules per Block': '8',
        'DNA Complement States': '2',
        'DNA Shuffle Space (32!)': '{:.2e}'.format(math.factorial(32)),
        'Per-Block Permutation Space': '{:.2e}'.format(8 * 2 * math.factorial(32)),
        'Total Effective Key Space': '2^128 x 2^320 x (8x2x32!)^N ~ 2^600+',
        'Brute Force @ 10^18/sec': 'Requires ~10^160 years',
    }


def calc_all_attack_metrics(data, user_key, alpha, beta, x0, y0, z0,
                            num_steps, method='ascon_dna', is_image=False):
    """Run ALL attack resistance tests at once."""
    results = {}

    # Key Sensitivity
    ks = key_sensitivity_analysis(data, user_key, alpha, beta, x0, y0, z0,
                                  num_steps, method, is_image, num_tests=3)
    for k, v in ks.items():
        if k != 'details':
            results[k] = v

    # Differential Attack
    da = differential_attack_resistance(data, user_key, alpha, beta, x0, y0, z0,
                                        num_steps, method, is_image, num_tests=3)
    for k, v in da.items():
        if k != 'details':
            results[k] = v

    # Avalanche Effect
    ae = avalanche_effect_test(user_key, alpha, beta, x0, y0, z0, num_steps, method)
    for k, v in ae.items():
        if k != 'bit_changes':
            results[k] = v

    # Get cipher bytes for NIST tests
    if is_image:
        enc = encrypt_image(data, user_key, alpha, beta, x0, y0, z0, num_steps, method)
    else:
        enc = encrypt_text(data, user_key, alpha, beta, x0, y0, z0, num_steps, method)
    cipher_bytes = [int(v) % 256 for v in enc['ciphertext_list']]

    # NIST Frequency Test
    ft = frequency_test(cipher_bytes)
    results['Frequency Test p-value'] = ft['p_value']
    results['Frequency Test'] = ft['result']

    # NIST Runs Test
    rt = runs_test(cipher_bytes)
    results['Runs Test p-value'] = rt['p_value']
    results['Runs Test'] = rt['result']

    # Serial Correlation
    sc = serial_correlation_test(cipher_bytes, lag=1)
    results.update(sc)

    # Block Entropy
    be = information_entropy_per_block(cipher_bytes)
    results.update(be)

    # Known-Plaintext Resistance
    kp = known_plaintext_resistance(user_key, alpha, beta, x0, y0, z0, num_steps, method)
    results.update(kp)

    # Key Space
    kspace = calc_key_space()
    results['Effective Key Space'] = kspace['Total Effective Key Space']

    return results
