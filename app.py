"""
Quantum-Ascon-DNA Cipher - Streamlit Web Interface
Supports: Text & Image Encryption, Decryption, Statistical Analysis, Comparison
3D Quantum Logistic Map + Ascon-128 AEAD + DNA Dynamic Permutation
"""

import streamlit as st
import numpy as np
import pandas as pd
import time
import io
from PIL import Image
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import quantum_ascon_core as qac

# ============================================================
# Page Configuration
# ============================================================
st.set_page_config(
    page_title="Quantum-Ascon-DNA Cipher",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("Quantum-Ascon-DNA Cipher")
st.markdown("**3D Quantum Logistic Map + Ascon-128 AEAD + DNA Dynamic Permutation**")

# ============================================================
# Session State Initialization
# ============================================================
defaults = {
    'quantum_generated': False,
    'chaotic_bytes': None,
    'quantum_xs': None, 'quantum_ys': None, 'quantum_zs': None,
    'plaintext': '', 'ciphertext': None, 'tag': None,
    'ciphertext_method': '', 'encryption_metrics': None,
    'decrypted_text': '',
    'original_image': None, 'encrypted_image': None,
    'encrypted_image_data': None, 'image_tag': None,
    'image_h': 0, 'image_w': 0, 'image_method': '',
    'image_metrics': None, 'decrypted_image': None,
    'data_mode': 'Text', 'comparison_results': None,
}
for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ============================================================
# Sidebar - Quantum Map Parameters
# ============================================================
with st.sidebar:
    st.header("Quantum Map Parameters")

    st.subheader("Initial Conditions")
    col1, col2 = st.columns(2)
    with col1:
        x0 = st.number_input("x0", value=0.45, min_value=0.01, max_value=0.99,
                              format="%.6f")
        z0 = st.number_input("z0", value=0.13, min_value=0.01, max_value=0.99,
                              format="%.6f")
    with col2:
        y0 = st.number_input("y0", value=0.12, min_value=0.01, max_value=0.99,
                              format="%.6f")

    st.subheader("System Parameters")
    alpha = st.number_input("alpha", value=3.78, min_value=3.57, max_value=4.0,
                            format="%.4f")
    beta = st.number_input("beta", value=0.15, min_value=0.0, max_value=0.5,
                           format="%.4f")

    num_steps = st.number_input("Number of Steps", value=10000, min_value=100,
                                step=1000)

    st.divider()

    st.subheader("User Key")
    user_key = st.text_input("Secret Key", value="my_secret_key_2024",
                             type="password")

    st.divider()

    if st.button("Generate Quantum Sequence", use_container_width=True):
        with st.spinner("Generating 3D Quantum Logistic Map..."):
            chaotic_bytes, xs, ys, zs = qac.quantum_logistic_3d(
                x0, y0, z0, alpha, beta, num_steps
            )
            st.session_state.chaotic_bytes = chaotic_bytes
            st.session_state.quantum_xs = xs
            st.session_state.quantum_ys = ys
            st.session_state.quantum_zs = zs
            st.session_state.quantum_generated = True
        st.success("Quantum Sequence Ready")

    st.divider()

    # Status
    st.subheader("Status")
    st.write(f"Quantum Map: "
             f"{'Ready' if st.session_state.quantum_generated else 'Not Generated'}")
    if st.session_state.ciphertext is not None:
        st.write(f"Text Encrypted: {len(st.session_state.ciphertext)} bytes")
    if st.session_state.encrypted_image_data is not None:
        st.write(f"Image Encrypted: "
                 f"{st.session_state.image_h}x{st.session_state.image_w}")

# ============================================================
# Method Selection
# ============================================================
METHODS = {
    'Quantum-Ascon + DNA': 'ascon_dna',
    'Quantum-Ascon (Standard)': 'ascon_standard',
}

# ============================================================
# Data Mode Selection
# ============================================================
data_mode = st.radio("Data Type", ["Text", "Image"], horizontal=True,
                     key="data_mode_radio")
st.session_state.data_mode = data_mode

# ============================================================
# Tabs
# ============================================================
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Encryption",
    "Decryption",
    "Statistical Analysis",
    "Comparison",
    "Attack Resistance",
    "Quantum Visualization"
])

# ============================================================
# Tab 1: Encryption
# ============================================================
with tab1:
    st.header("Encryption")

    if data_mode == "Text":
        # ---- TEXT ENCRYPTION ----
        col_input, col_output = st.columns(2)

        with col_input:
            st.subheader("Text Input")
            input_method = st.radio("Input Method", ["Text Input", "File Upload"],
                                     horizontal=True, key="enc_input_method")

            if input_method == "Text Input":
                plaintext = st.text_area("Enter Plaintext", height=200,
                                         placeholder="Type or paste your text here...")
            else:
                uploaded_file = st.file_uploader("Upload Text File", type=['txt'],
                                                  key="enc_text_file")
                if uploaded_file is not None:
                    plaintext = uploaded_file.read().decode('utf-8')
                    st.text_area("File Content", plaintext, height=200, disabled=True)
                else:
                    plaintext = ""

            if plaintext:
                st.info(f"Text Length: {len(plaintext)} characters")

        with col_output:
            st.subheader("Settings & Output")
            method_name = st.selectbox("Encryption Method", list(METHODS.keys()),
                                        key="enc_text_method")
            method = METHODS[method_name]

            if st.button("Encrypt Text", type="primary", use_container_width=True):
                if not plaintext:
                    st.error("Please enter text to encrypt")
                else:
                    with st.spinner("Encrypting..."):
                        result = qac.encrypt_text(
                            plaintext, user_key, alpha, beta,
                            x0, y0, z0, num_steps, method
                        )

                    st.session_state.plaintext = plaintext
                    st.session_state.ciphertext = result['ciphertext']
                    st.session_state.tag = result['tag']
                    st.session_state.nonce = result['nonce']
                    st.session_state.ciphertext_method = method
                    st.session_state.encryption_metrics = {
                        'elapsed': result['elapsed'],
                        'throughput': result['throughput'],
                    }

                    # Also store quantum data if available
                    if 'quantum_data' in result:
                        qd = result['quantum_data']
                        st.session_state.quantum_xs = qd['xs']
                        st.session_state.quantum_ys = qd['ys']
                        st.session_state.quantum_zs = qd['zs']
                        st.session_state.chaotic_bytes = qd['chaotic_bytes']
                        st.session_state.quantum_generated = True

                    st.success("Encryption Complete!")
                    col_m1, col_m2 = st.columns(2)
                    col_m1.metric("Time (sec)", f"{result['elapsed']:.4f}")
                    col_m2.metric("Throughput (KB/s)", f"{result['throughput']:.2f}")

            # Display ciphertext
            if st.session_state.ciphertext is not None:
                cipher_list = list(st.session_state.ciphertext)
                cipher_hex = ' '.join(f'{b:02x}' for b in st.session_state.ciphertext[:200])
                st.text_area("Ciphertext (hex, first 200 bytes)", cipher_hex,
                             height=150, disabled=True)
                st.download_button(
                    "Download Ciphertext",
                    data=st.session_state.ciphertext,
                    file_name="quantum_ascon_encrypted.bin",
                    mime="application/octet-stream"
                )

    else:
        # ---- IMAGE ENCRYPTION ----
        col_img_in, col_img_out = st.columns(2)

        with col_img_in:
            st.subheader("Image Input")
            uploaded_img = st.file_uploader("Upload Image",
                                             type=['png', 'jpg', 'jpeg', 'bmp', 'tiff'],
                                             key="enc_img_file")

            if uploaded_img is not None:
                img = Image.open(uploaded_img).convert('RGB')
                img_array = np.array(img)
                st.image(img, caption=f"Original Image "
                         f"({img_array.shape[1]}x{img_array.shape[0]})",
                         use_container_width=True)
                st.info(f"Size: {img_array.shape[1]}x{img_array.shape[0]} | "
                        f"Pixels: {img_array.shape[0] * img_array.shape[1]:,} | "
                        f"Bytes: {img_array.size:,}")
                st.session_state.original_image = img_array
            else:
                img_array = st.session_state.original_image

        with col_img_out:
            st.subheader("Settings & Output")
            method_name_img = st.selectbox("Encryption Method", list(METHODS.keys()),
                                            key="enc_img_method")
            method_img = METHODS[method_name_img]

            if st.button("Encrypt Image", type="primary", use_container_width=True):
                if img_array is None:
                    st.error("Please upload an image first")
                else:
                    with st.spinner("Encrypting image..."):
                        result = qac.encrypt_image(
                            img_array, user_key, alpha, beta,
                            x0, y0, z0, num_steps, method_img
                        )

                    st.session_state.encrypted_image_data = result['ciphertext']
                    st.session_state.image_tag = result['tag']
                    st.session_state.image_nonce = result['nonce']
                    st.session_state.image_h = result['h']
                    st.session_state.image_w = result['w']
                    st.session_state.image_method = method_img
                    st.session_state.image_metrics = {
                        'elapsed': result['elapsed'],
                        'throughput': result['throughput'],
                    }

                    # Also store quantum data
                    if 'quantum_data' in result:
                        qd = result['quantum_data']
                        st.session_state.quantum_xs = qd['xs']
                        st.session_state.quantum_ys = qd['ys']
                        st.session_state.quantum_zs = qd['zs']
                        st.session_state.chaotic_bytes = qd['chaotic_bytes']
                        st.session_state.quantum_generated = True

                    # Build encrypted image for display
                    enc_pixels = list(result['ciphertext'])[4:]  # skip 4-byte header
                    total_px = result['h'] * result['w'] * 3
                    enc_pixels = enc_pixels[:total_px]
                    enc_arr = np.array([v % 256 for v in enc_pixels],
                                       dtype=np.uint8).reshape(
                                           (result['h'], result['w'], 3))
                    st.session_state.encrypted_image = enc_arr

                    st.success("Image Encryption Complete!")
                    col_m1, col_m2 = st.columns(2)
                    col_m1.metric("Time (sec)", f"{result['elapsed']:.4f}")
                    col_m2.metric("Throughput (KB/s)", f"{result['throughput']:.2f}")

            # Display encrypted image
            if st.session_state.encrypted_image is not None:
                st.image(st.session_state.encrypted_image,
                         caption="Encrypted Image", use_container_width=True)

                enc_bytes = st.session_state.encrypted_image_data
                st.download_button(
                    "Download Encrypted Data",
                    data=enc_bytes,
                    file_name="quantum_ascon_encrypted_image.bin",
                    mime="application/octet-stream"
                )

# ============================================================
# Tab 2: Decryption (with Ascon Tag Verification)
# ============================================================
with tab2:
    st.header("Decryption")

    if data_mode == "Text":
        # ---- TEXT DECRYPTION ----
        col_dec_in, col_dec_out = st.columns(2)

        with col_dec_in:
            st.subheader("Ciphertext Input")
            if st.session_state.ciphertext is not None:
                st.info(f"Ciphertext loaded: {len(st.session_state.ciphertext)} bytes")
                st.info(f"Tag loaded: {len(st.session_state.tag)} bytes")
                use_existing = st.checkbox("Use encrypted data from Tab 1", value=True,
                                            key="dec_text_use")
            else:
                use_existing = False
                st.warning("No encrypted data. Encrypt first in Tab 1.")

        with col_dec_out:
            st.subheader("Decryption Output")
            dec_method_name = st.selectbox("Decryption Method", list(METHODS.keys()),
                                           key="dec_text_method")
            dec_method = METHODS[dec_method_name]

            if st.button("Decrypt Text", type="primary", use_container_width=True):
                if not use_existing or st.session_state.ciphertext is None:
                    st.error("No ciphertext to decrypt")
                else:
                    with st.spinner("Decrypting..."):
                        result = qac.decrypt_text(
                            st.session_state.ciphertext,
                            st.session_state.tag,
                            st.session_state.nonce,
                            user_key, alpha, beta,
                            x0, y0, z0, num_steps, dec_method
                        )

                    # Show authentication status PROMINENTLY
                    if result['verified']:
                        st.success("Authentication VERIFIED - Ascon-128 Tag is Valid")
                    else:
                        st.error("Authentication FAILED - Ascon-128 Tag Mismatch! "
                                 "Data may be tampered or wrong key used.")

                    st.session_state.decrypted_text = result['plaintext_str']
                    st.metric("Decryption Time (sec)", f"{result['elapsed']:.4f}")

                    if result['verified']:
                        st.text_area("Decrypted Plaintext", result['plaintext_str'],
                                     height=200, disabled=True)

                        # Verify against original
                        if st.session_state.plaintext:
                            original = st.session_state.plaintext
                            decrypted = result['plaintext_str']
                            if original == decrypted:
                                st.success("Verification: MATCH - Decrypted text "
                                           "matches original!")
                            else:
                                st.error("Verification: MISMATCH")
                                match_count = sum(1 for a, b in
                                                  zip(original, decrypted) if a == b)
                                total = max(len(original), len(decrypted))
                                st.write(f"Match rate: {match_count}/{total} "
                                         f"({100 * match_count / total:.2f}%)")

    else:
        # ---- IMAGE DECRYPTION ----
        col_idec_in, col_idec_out = st.columns(2)

        with col_idec_in:
            st.subheader("Encrypted Image Input")
            if st.session_state.encrypted_image_data is not None:
                st.info(f"Encrypted image loaded: "
                        f"{st.session_state.image_h}x{st.session_state.image_w}")
                st.info(f"Tag loaded: {len(st.session_state.image_tag)} bytes")
                st.image(st.session_state.encrypted_image,
                         caption="Encrypted Image", use_container_width=True)
                use_existing_img = True
            else:
                use_existing_img = False
                st.warning("No encrypted image. Encrypt an image in Tab 1 first.")

        with col_idec_out:
            st.subheader("Decryption Output")
            dec_img_method_name = st.selectbox("Decryption Method",
                                                list(METHODS.keys()),
                                                key="dec_img_method")
            dec_img_method = METHODS[dec_img_method_name]

            if st.button("Decrypt Image", type="primary", use_container_width=True):
                if not use_existing_img or st.session_state.encrypted_image_data is None:
                    st.error("No encrypted image to decrypt")
                else:
                    with st.spinner("Decrypting image..."):
                        result = qac.decrypt_image(
                            st.session_state.encrypted_image_data,
                            st.session_state.image_tag,
                            st.session_state.image_nonce,
                            st.session_state.image_h,
                            st.session_state.image_w,
                            user_key, alpha, beta,
                            x0, y0, z0, num_steps, dec_img_method
                        )

                    # Show authentication status PROMINENTLY
                    if result['verified']:
                        st.success("Authentication VERIFIED - Ascon-128 Tag is Valid")
                    else:
                        st.error("Authentication FAILED - Ascon-128 Tag Mismatch! "
                                 "Data may be tampered or wrong key used.")

                    st.metric("Decryption Time (sec)", f"{result['elapsed']:.4f}")

                    if result['verified'] and result['image'] is not None:
                        st.session_state.decrypted_image = result['image']
                        st.image(result['image'], caption="Decrypted Image",
                                 use_container_width=True)

                        # Verify against original
                        if st.session_state.original_image is not None:
                            orig = st.session_state.original_image
                            dec = result['image']
                            if orig.shape == dec.shape and np.array_equal(orig, dec):
                                st.success("Verification: MATCH - Decrypted image "
                                           "matches original!")
                            else:
                                st.error("Verification: MISMATCH")
                                if orig.shape == dec.shape:
                                    diff = np.sum(orig != dec)
                                    total = orig.size
                                    st.write(f"Pixel match rate: "
                                             f"{(total - diff)}/{total} "
                                             f"({100 * (total - diff) / total:.2f}%)")

# ============================================================
# Tab 3: Statistical Analysis
# ============================================================
with tab3:
    st.header("Statistical Analysis")

    if data_mode == "Text":
        # ---- TEXT STATISTICS ----
        if st.session_state.ciphertext is not None and st.session_state.plaintext:
            A = list(str.encode(st.session_state.plaintext))
            B = list(st.session_state.ciphertext)

            if len(A) == len(B):
                metrics = qac.calc_all_metrics(A, B)

                st.subheader("Security Metrics")
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("NPCR", f"{metrics['NPCR']:.6f}")
                col2.metric("UACI", f"{metrics['UACI']:.6f}")
                col3.metric("Entropy [Original]",
                             f"{metrics['Shannon Entropy [Original]']:.6f}")
                col4.metric("Entropy [Encrypted]",
                             f"{metrics['Shannon Entropy [Encrypted]']:.6f}")

                col5, col6, col7, col8 = st.columns(4)
                col5.metric("Variation [Original]",
                             f"{metrics['Variation [Original]']:.6f}")
                col6.metric("Variation [Encrypted]",
                             f"{metrics['Variation [Encrypted]']:.6f}")
                col7.metric("MSE", f"{metrics['Mean Squared Error']:.2f}")
                col8.metric("Correlation",
                             f"{metrics['Correlation Coefficient']:.6f}")

                col9, col10, col11, col12 = st.columns(4)
                col9.metric("Encryption Quality",
                             f"{metrics['Encryption Quality']:.4f}")
                col10.metric("Hamming Distance",
                              f"{metrics['Hamming Distance']:.6f}")

                if st.session_state.encryption_metrics:
                    col11.metric("Time (sec)",
                                 f"{st.session_state.encryption_metrics['elapsed']:.4f}")
                    col12.metric("Throughput (KB/s)",
                                 f"{st.session_state.encryption_metrics['throughput']:.2f}")

                st.subheader("All Metrics")
                metrics_df = pd.DataFrame(list(metrics.items()),
                                           columns=['Metric', 'Value'])
                st.dataframe(metrics_df, use_container_width=True, hide_index=True)

                csv = metrics_df.to_csv(index=False)
                st.download_button("Download Metrics CSV", data=csv,
                                    file_name="quantum_ascon_text_metrics.csv",
                                    mime="text/csv")
            else:
                st.warning(f"Length mismatch: Original={len(A)}, Encrypted={len(B)}. "
                           f"Ascon-128 may produce different-length ciphertext.")
                # Still calculate on min-length
                min_len = min(len(A), len(B))
                if min_len > 0:
                    metrics = qac.calc_all_metrics(A[:min_len], B[:min_len])
                    st.subheader(f"Security Metrics (on first {min_len} bytes)")
                    col1, col2, col3, col4 = st.columns(4)
                    col1.metric("NPCR", f"{metrics['NPCR']:.6f}")
                    col2.metric("UACI", f"{metrics['UACI']:.6f}")
                    col3.metric("Entropy [Original]",
                                 f"{metrics['Shannon Entropy [Original]']:.6f}")
                    col4.metric("Entropy [Encrypted]",
                                 f"{metrics['Shannon Entropy [Encrypted]']:.6f}")

                    col5, col6, col7, col8 = st.columns(4)
                    col5.metric("Variation [Original]",
                                 f"{metrics['Variation [Original]']:.6f}")
                    col6.metric("Variation [Encrypted]",
                                 f"{metrics['Variation [Encrypted]']:.6f}")
                    col7.metric("MSE", f"{metrics['Mean Squared Error']:.2f}")
                    col8.metric("Correlation",
                                 f"{metrics['Correlation Coefficient']:.6f}")

                    col9, col10, col11, col12 = st.columns(4)
                    col9.metric("Encryption Quality",
                                 f"{metrics['Encryption Quality']:.4f}")
                    col10.metric("Hamming Distance",
                                  f"{metrics['Hamming Distance']:.6f}")

                    if st.session_state.encryption_metrics:
                        col11.metric("Time (sec)",
                                     f"{st.session_state.encryption_metrics['elapsed']:.4f}")
                        col12.metric("Throughput (KB/s)",
                                     f"{st.session_state.encryption_metrics['throughput']:.2f}")

                    st.subheader("All Metrics")
                    metrics_df = pd.DataFrame(list(metrics.items()),
                                               columns=['Metric', 'Value'])
                    st.dataframe(metrics_df, use_container_width=True, hide_index=True)

                    csv = metrics_df.to_csv(index=False)
                    st.download_button("Download Metrics CSV", data=csv,
                                        file_name="quantum_ascon_text_metrics.csv",
                                        mime="text/csv")
        else:
            st.info("Encrypt text in Tab 1 first to see statistical analysis.")

    else:
        # ---- IMAGE STATISTICS ----
        if (st.session_state.original_image is not None and
                st.session_state.encrypted_image is not None):

            orig = st.session_state.original_image
            enc = st.session_state.encrypted_image

            with st.spinner("Calculating image metrics..."):
                metrics = qac.calc_image_metrics(orig, enc)

            # Global metrics
            st.subheader("Global Security Metrics")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("NPCR", f"{metrics['NPCR']:.6f}")
            col2.metric("UACI", f"{metrics['UACI']:.6f}")
            col3.metric("PSNR (dB)", f"{metrics['PSNR (dB)']:.4f}")
            col4.metric("SSIM", f"{metrics['SSIM']:.6f}")

            col5, col6, col7, col8 = st.columns(4)
            col5.metric("Entropy [Original]",
                         f"{metrics['Shannon Entropy [Original]']:.6f}")
            col6.metric("Entropy [Encrypted]",
                         f"{metrics['Shannon Entropy [Encrypted]']:.6f}")
            col7.metric("MSE", f"{metrics['Mean Squared Error']:.2f}")
            col8.metric("Encryption Quality",
                         f"{metrics['Encryption Quality']:.4f}")

            if st.session_state.image_metrics:
                col_t1, col_t2 = st.columns(2)
                col_t1.metric("Time (sec)",
                              f"{st.session_state.image_metrics['elapsed']:.4f}")
                col_t2.metric("Throughput (KB/s)",
                              f"{st.session_state.image_metrics['throughput']:.2f}")

            # Per-channel metrics
            st.subheader("Per-Channel Analysis")
            for ch_name in ['R', 'G', 'B']:
                with st.expander(f"Channel {ch_name}", expanded=True):
                    c1, c2, c3, c4 = st.columns(4)
                    c1.metric(f"NPCR [{ch_name}]",
                              f"{metrics[f'NPCR [{ch_name}]']:.6f}")
                    c2.metric(f"UACI [{ch_name}]",
                              f"{metrics[f'UACI [{ch_name}]']:.6f}")
                    c3.metric(f"Entropy [{ch_name}] Orig",
                              f"{metrics[f'Entropy [{ch_name}] Original']:.6f}")
                    c4.metric(f"Entropy [{ch_name}] Enc",
                              f"{metrics[f'Entropy [{ch_name}] Encrypted']:.6f}")

                    c5, c6, c7 = st.columns(3)
                    c5.metric(f"Chi-Square [{ch_name}]",
                              f"{metrics[f'Chi-Square [{ch_name}]']:.4f}")

            # Correlation table
            st.subheader("Adjacent Pixel Correlation")
            corr_data = []
            for ch_name in ['R', 'G', 'B']:
                for direction in ['Horizontal', 'Vertical', 'Diagonal']:
                    corr_data.append({
                        'Channel': ch_name,
                        'Direction': direction,
                        'Original': metrics[
                            f'Correlation {direction} [{ch_name}] Original'],
                        'Encrypted': metrics[
                            f'Correlation {direction} [{ch_name}] Encrypted'],
                    })
            corr_df = pd.DataFrame(corr_data)
            st.dataframe(corr_df, use_container_width=True, hide_index=True)

            # Histograms
            st.subheader("Histograms")
            col_hist1, col_hist2 = st.columns(2)
            with col_hist1:
                st.write("**Original Image Histogram**")
                hist_data = {}
                for idx, ch in enumerate(['R', 'G', 'B']):
                    hist_vals = np.histogram(orig[:, :, idx], bins=256,
                                             range=(0, 256))[0]
                    hist_data[ch] = hist_vals
                hist_df = pd.DataFrame(hist_data)
                st.line_chart(hist_df)

            with col_hist2:
                st.write("**Encrypted Image Histogram**")
                hist_data_enc = {}
                for idx, ch in enumerate(['R', 'G', 'B']):
                    hist_vals = np.histogram(enc[:, :, idx], bins=256,
                                             range=(0, 256))[0]
                    hist_data_enc[ch] = hist_vals
                hist_df_enc = pd.DataFrame(hist_data_enc)
                st.line_chart(hist_df_enc)

            # Full metrics table
            st.subheader("All Metrics")
            metrics_df = pd.DataFrame(list(metrics.items()),
                                       columns=['Metric', 'Value'])
            st.dataframe(metrics_df, use_container_width=True, hide_index=True)

            csv = metrics_df.to_csv(index=False)
            st.download_button("Download Image Metrics CSV", data=csv,
                                file_name="quantum_ascon_image_metrics.csv",
                                mime="text/csv")

            # Side-by-side images
            st.subheader("Visual Comparison")
            col_v1, col_v2, col_v3 = st.columns(3)
            with col_v1:
                st.image(orig, caption="Original", use_container_width=True)
            with col_v2:
                st.image(enc, caption="Encrypted", use_container_width=True)
            with col_v3:
                if st.session_state.decrypted_image is not None:
                    st.image(st.session_state.decrypted_image,
                             caption="Decrypted", use_container_width=True)
                else:
                    st.info("Decrypt in Tab 2 to see comparison")
        else:
            st.info("Encrypt an image in Tab 1 first to see statistical analysis.")

# ============================================================
# Tab 4: Comparison
# ============================================================
with tab4:
    st.header("Method Comparison")

    if data_mode == "Text":
        # ---- TEXT COMPARISON ----
        if not st.session_state.plaintext:
            st.info("Enter and encrypt text in Tab 1 first.")
        else:
            plaintext = st.session_state.plaintext
            st.write(f"Comparing all methods on: **{len(plaintext)} characters**")

            if st.button("Run Text Comparison", type="primary",
                         use_container_width=True):
                A = list(str.encode(plaintext))
                results = {}
                progress_text = st.empty()
                progress_bar = st.progress(0)
                total_methods = len(METHODS)

                for idx, (name, method) in enumerate(METHODS.items()):
                    progress_text.text(f"Running: {name}...")
                    progress_bar.progress(idx / total_methods)

                    enc_result = qac.encrypt_text(
                        plaintext, user_key, alpha, beta,
                        x0, y0, z0, num_steps, method
                    )
                    B = list(enc_result['ciphertext'])

                    min_len = min(len(A), len(B))
                    if min_len > 0:
                        m = qac.calc_all_metrics(A[:min_len], B[:min_len])
                        m['Time (sec)'] = round(enc_result['elapsed'], 6)
                        m['Throughput (KB/s)'] = round(enc_result['throughput'], 2)

                        # Verify decryption
                        dec_result = qac.decrypt_text(
                            enc_result['ciphertext'], enc_result['tag'],
                            enc_result['nonce'],
                            user_key, alpha, beta,
                            x0, y0, z0, num_steps, method
                        )
                        m['Ascon Verified'] = dec_result['verified']
                        m['Decryption Verified'] = (
                            dec_result['plaintext_str'] == plaintext
                        )
                        results[name] = m

                progress_bar.progress(1.0)
                progress_text.text("Comparison Complete!")
                st.session_state.comparison_results = results

            if st.session_state.comparison_results and data_mode == "Text":
                results = st.session_state.comparison_results

                st.subheader("Results Table")
                df = pd.DataFrame(results).T
                df.index.name = "Method"
                st.dataframe(df, use_container_width=True)

                st.subheader("Visual Comparison")
                chart_metrics = ['NPCR', 'UACI', 'Shannon Entropy [Encrypted]',
                                 'Correlation Coefficient', 'Encryption Quality',
                                 'Hamming Distance']
                col_c1, col_c2 = st.columns(2)
                for idx, metric_name in enumerate(chart_metrics):
                    chart_data = {n: vals.get(metric_name, 0)
                                  for n, vals in results.items()}
                    chart_df = pd.DataFrame(
                        list(chart_data.items()),
                        columns=['Method', metric_name]
                    ).set_index('Method')
                    if idx % 2 == 0:
                        with col_c1:
                            st.write(f"**{metric_name}**")
                            st.bar_chart(chart_df)
                    else:
                        with col_c2:
                            st.write(f"**{metric_name}**")
                            st.bar_chart(chart_df)

                csv = df.to_csv()
                st.download_button("Download Comparison CSV", data=csv,
                                    file_name="quantum_ascon_text_comparison.csv",
                                    mime="text/csv")

    else:
        # ---- IMAGE COMPARISON ----
        if st.session_state.original_image is None:
            st.info("Upload and encrypt an image in Tab 1 first.")
        else:
            img_arr = st.session_state.original_image
            st.write(f"Comparing all methods on: "
                     f"**{img_arr.shape[1]}x{img_arr.shape[0]} image**")

            if st.button("Run Image Comparison", type="primary",
                         use_container_width=True):
                results = {}
                progress_text = st.empty()
                progress_bar = st.progress(0)
                total_methods = len(METHODS)

                for idx, (name, method) in enumerate(METHODS.items()):
                    progress_text.text(f"Running: {name}...")
                    progress_bar.progress(idx / total_methods)

                    enc_result = qac.encrypt_image(
                        img_arr, user_key, alpha, beta,
                        x0, y0, z0, num_steps, method
                    )

                    # Build encrypted image array for metrics
                    enc_pixels = list(enc_result['ciphertext'])[4:]
                    total_px = enc_result['h'] * enc_result['w'] * 3
                    enc_pixels = enc_pixels[:total_px]
                    enc_img = np.array([v % 256 for v in enc_pixels],
                                       dtype=np.uint8).reshape(
                                           (enc_result['h'], enc_result['w'], 3))

                    m = qac.calc_image_metrics(img_arr, enc_img)
                    m['Time (sec)'] = round(enc_result['elapsed'], 6)
                    m['Throughput (KB/s)'] = round(enc_result['throughput'], 2)

                    # Verify decryption
                    dec_result = qac.decrypt_image(
                        enc_result['ciphertext'], enc_result['tag'],
                        enc_result['nonce'],
                        enc_result['h'], enc_result['w'],
                        user_key, alpha, beta,
                        x0, y0, z0, num_steps, method
                    )
                    m['Ascon Verified'] = dec_result['verified']
                    m['Decryption Verified'] = bool(
                        dec_result['image'] is not None and
                        np.array_equal(img_arr, dec_result['image'])
                    )
                    results[name] = m

                progress_bar.progress(1.0)
                progress_text.text("Comparison Complete!")
                st.session_state.comparison_results = results

            if st.session_state.comparison_results and data_mode == "Image":
                results = st.session_state.comparison_results

                st.subheader("Results Table")
                key_metrics = ['NPCR', 'UACI', 'Shannon Entropy [Encrypted]',
                               'PSNR (dB)', 'SSIM', 'Mean Squared Error',
                               'Encryption Quality', 'Hamming Distance',
                               'Time (sec)', 'Throughput (KB/s)',
                               'Ascon Verified', 'Decryption Verified']
                filtered = {}
                for name, vals in results.items():
                    filtered[name] = {k: vals[k] for k in key_metrics if k in vals}

                df = pd.DataFrame(filtered).T
                df.index.name = "Method"
                st.dataframe(df, use_container_width=True)

                st.subheader("Visual Comparison")
                chart_metrics = ['NPCR', 'UACI', 'PSNR (dB)', 'SSIM',
                                 'Shannon Entropy [Encrypted]', 'Encryption Quality']
                col_c1, col_c2 = st.columns(2)
                for idx, metric_name in enumerate(chart_metrics):
                    chart_data = {n: vals.get(metric_name, 0)
                                  for n, vals in results.items()}
                    chart_df = pd.DataFrame(
                        list(chart_data.items()),
                        columns=['Method', metric_name]
                    ).set_index('Method')
                    if idx % 2 == 0:
                        with col_c1:
                            st.write(f"**{metric_name}**")
                            st.bar_chart(chart_df)
                    else:
                        with col_c2:
                            st.write(f"**{metric_name}**")
                            st.bar_chart(chart_df)

                # Per-channel correlation comparison
                st.subheader("Per-Channel Correlation (Encrypted)")
                corr_compare = {}
                for name, vals in results.items():
                    corr_compare[name] = {}
                    for ch in ['R', 'G', 'B']:
                        for d in ['Horizontal', 'Vertical', 'Diagonal']:
                            key = f'Correlation {d} [{ch}] Encrypted'
                            if key in vals:
                                corr_compare[name][f'{ch}-{d}'] = vals[key]
                corr_df = pd.DataFrame(corr_compare).T
                st.dataframe(corr_df, use_container_width=True)

                # Full CSV
                full_df = pd.DataFrame(results).T
                csv = full_df.to_csv()
                st.download_button("Download Full Comparison CSV", data=csv,
                                    file_name="quantum_ascon_image_comparison.csv",
                                    mime="text/csv")

# ============================================================
# Tab 5: Attack Resistance
# ============================================================
with tab5:
    st.header("Attack Resistance Analysis")
    st.markdown("""
    Comprehensive security tests measuring cipher resilience against:
    **Key Sensitivity**, **Differential Attacks**, **Avalanche Effect**,
    **NIST Randomness Tests**, **Known-Plaintext Attacks**, and **Key Space Analysis**.
    """)

    if data_mode == "Text":
        # ---- TEXT ATTACK RESISTANCE ----
        if st.session_state.ciphertext is not None and st.session_state.plaintext:
            method_attack = st.session_state.ciphertext_method or 'ascon_dna'

            if st.button("Run Attack Resistance Tests (Text)", type="primary",
                          use_container_width=True, key="attack_text_btn"):
                st.info("Running comprehensive attack tests... "
                        "This may take a moment.")

                progress_bar = st.progress(0, text="Starting tests...")

                # 1. Key Sensitivity
                progress_bar.progress(0.1, text="1/9 Key Sensitivity Analysis...")
                ks = qac.key_sensitivity_analysis(
                    st.session_state.plaintext, user_key, alpha, beta,
                    x0, y0, z0, num_steps, method_attack, is_image=False,
                    num_tests=3)

                # 2. Differential
                progress_bar.progress(0.2, text="2/9 Differential Attack Resistance...")
                da = qac.differential_attack_resistance(
                    st.session_state.plaintext, user_key, alpha, beta,
                    x0, y0, z0, num_steps, method_attack, is_image=False,
                    num_tests=3)

                # 3. Avalanche
                progress_bar.progress(0.35, text="3/9 Avalanche Effect Test...")
                ae = qac.avalanche_effect_test(
                    user_key, alpha, beta, x0, y0, z0, num_steps, method_attack)

                # 4. NIST Frequency
                progress_bar.progress(0.45, text="4/9 NIST Frequency Test...")
                cipher_bytes = [int(v) % 256 for v in st.session_state.ciphertext]
                ft = qac.frequency_test(cipher_bytes)

                # 5. NIST Runs
                progress_bar.progress(0.55, text="5/9 NIST Runs Test...")
                rt = qac.runs_test(cipher_bytes)

                # 6. Serial Correlation
                progress_bar.progress(0.65, text="6/9 Serial Correlation Test...")
                sc = qac.serial_correlation_test(cipher_bytes, lag=1)

                # 7. Block Entropy
                progress_bar.progress(0.75, text="7/9 Block Entropy Analysis...")
                be = qac.information_entropy_per_block(cipher_bytes)

                # 8. Known-Plaintext
                progress_bar.progress(0.85, text="8/9 Known-Plaintext Resistance...")
                kp = qac.known_plaintext_resistance(
                    user_key, alpha, beta, x0, y0, z0, num_steps, method_attack)

                # 9. Key Space
                progress_bar.progress(0.95, text="9/9 Key Space Analysis...")
                kspace = qac.calc_key_space()

                progress_bar.progress(1.0, text="All tests complete!")

                st.session_state['attack_results_text'] = {
                    'key_sensitivity': ks,
                    'differential': da,
                    'avalanche': ae,
                    'frequency': ft,
                    'runs': rt,
                    'serial_corr': sc,
                    'block_entropy': be,
                    'known_plaintext': kp,
                    'key_space': kspace,
                }

            # Display results
            if ('attack_results_text' in st.session_state and
                    st.session_state['attack_results_text']):
                ar = st.session_state['attack_results_text']

                # --- KEY SENSITIVITY ---
                st.subheader("1. Key Sensitivity Analysis")
                st.markdown("*Tiny perturbation in quantum map initial conditions "
                            "and measuring ciphertext change*")
                ks = ar['key_sensitivity']
                c1, c2, c3 = st.columns(3)
                c1.metric("Avg NPCR",
                          f"{ks['Avg NPCR (Key Sensitivity)']:.6f}",
                          help="Ideal: > 0.99 (99%+ bytes changed)")
                c2.metric("Avg UACI",
                          f"{ks['Avg UACI (Key Sensitivity)']:.6f}",
                          help="Ideal: ~ 0.3346 (33.46%)")
                c3.metric("Avg Hamming",
                          f"{ks['Avg Hamming (Key Sensitivity)']:.6f}",
                          help="Ideal: ~ 0.5")

                if 'details' in ks:
                    ks_df = pd.DataFrame(ks['details'])
                    st.dataframe(ks_df, use_container_width=True, hide_index=True)

                # --- DIFFERENTIAL ATTACK ---
                st.subheader("2. Differential Attack Resistance")
                st.markdown("*Changing 1 byte in plaintext and measuring "
                            "ciphertext change (NPCR/UACI)*")
                da = ar['differential']
                c1, c2, c3 = st.columns(3)
                c1.metric("Avg NPCR",
                          f"{da['Avg NPCR (Differential)']:.6f}",
                          help="Ideal: > 0.99")
                c2.metric("Avg UACI",
                          f"{da['Avg UACI (Differential)']:.6f}",
                          help="Ideal: ~ 0.3346")
                c3.metric("Avg Hamming",
                          f"{da['Avg Hamming (Differential)']:.6f}",
                          help="Ideal: ~ 0.5")

                if 'details' in da:
                    da_df = pd.DataFrame(da['details'])
                    st.dataframe(da_df, use_container_width=True, hide_index=True)

                # --- AVALANCHE EFFECT ---
                st.subheader("3. Avalanche Effect")
                st.markdown("*Flipping 1 bit in a block and measuring "
                            "bit-level change (ideal: 50%)*")
                ae = ar['avalanche']
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Avg Bits Changed",
                          f"{ae['Avg Bits Changed']:.2f}/{len(ae.get('bit_changes', []))}")
                c2.metric("Avalanche %", f"{ae['Avalanche (%)']:.2f}%",
                          help="Ideal: 50%")
                c3.metric("Min Bits", str(ae['Min Bits Changed']))
                c4.metric("Max Bits", str(ae['Max Bits Changed']))

                if 'bit_changes' in ae:
                    st.write("**Bit Changes Distribution**")
                    bit_df = pd.DataFrame({
                        'Bit Position': range(len(ae['bit_changes'])),
                        'Bits Changed': ae['bit_changes']
                    })
                    st.bar_chart(bit_df.set_index('Bit Position'))

                # --- NIST TESTS ---
                st.subheader("4. NIST Randomness Tests")
                col_nist1, col_nist2 = st.columns(2)
                with col_nist1:
                    ft = ar['frequency']
                    st.markdown("**Frequency (Monobit) Test**")
                    result_color = "green" if ft['result'] == 'PASS' else "red"
                    st.markdown(
                        f"Result: :{result_color}[**{ft['result']}**]")
                    st.write(f"p-value: {ft['p_value']:.6f} (threshold: > 0.01)")
                    st.write(f"S_obs: {ft['S_obs']:.6f}")

                with col_nist2:
                    rt = ar['runs']
                    st.markdown("**Runs Test**")
                    result_color = "green" if rt['result'] == 'PASS' else "red"
                    st.markdown(
                        f"Result: :{result_color}[**{rt['result']}**]")
                    st.write(f"p-value: {rt['p_value']:.6f} (threshold: > 0.01)")
                    st.write(f"V_obs: {rt['V_obs']}, pi: {rt['pi']:.6f}")

                # --- SERIAL CORRELATION ---
                st.subheader("5. Serial Correlation")
                st.markdown("*Correlation between consecutive bytes (ideal: 0.0)*")
                sc = ar['serial_corr']
                for key, val in sc.items():
                    st.metric(key, f"{val:.6f}", help="Ideal: close to 0.0")

                # --- BLOCK ENTROPY ---
                st.subheader("6. Per-Block Entropy")
                st.markdown("*Local randomness per 8-byte block (ideal: close to "
                            "3.0 for 8 bytes)*")
                be = ar['block_entropy']
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Avg Block Entropy", f"{be['Avg Block Entropy']:.4f}")
                c2.metric("Min Block Entropy", f"{be['Min Block Entropy']:.4f}")
                c3.metric("Max Block Entropy", f"{be['Max Block Entropy']:.4f}")
                c4.metric("Std Block Entropy", f"{be['Std Block Entropy']:.4f}")

                # --- KNOWN-PLAINTEXT ---
                st.subheader("7. Known-Plaintext Resistance")
                st.markdown("*Encrypting identical plaintext blocks should produce "
                            "unique ciphertext blocks (Ascon AEAD)*")
                kp = ar['known_plaintext']
                c1, c2, c3 = st.columns(3)
                c1.metric("Total Blocks",
                          str(kp['Total Identical Plaintext Blocks']))
                c2.metric("Unique Cipher Blocks",
                          str(kp['Unique Ciphertext Blocks']))
                all_diff = kp['All Different']
                c3.metric("All Different", "YES" if all_diff else "NO")
                if all_diff:
                    st.success("All identical plaintext blocks produced unique "
                               "ciphertext blocks!")
                else:
                    st.warning(f"Uniqueness Ratio: {kp['Uniqueness Ratio']:.6f}")

                # --- KEY SPACE ---
                st.subheader("8. Key Space Analysis")
                kspace = ar['key_space']
                kspace_df = pd.DataFrame(list(kspace.items()),
                                          columns=['Component', 'Value'])
                st.dataframe(kspace_df, use_container_width=True, hide_index=True)

                # --- SUMMARY TABLE ---
                st.divider()
                st.subheader("Attack Resistance Summary")
                summary_data = []
                summary_data.append(('Key Sensitivity - NPCR',
                                     ks['Avg NPCR (Key Sensitivity)'], '> 0.99',
                                     'PASS' if ks['Avg NPCR (Key Sensitivity)'] > 0.99
                                     else 'FAIL'))
                summary_data.append(('Key Sensitivity - UACI',
                                     ks['Avg UACI (Key Sensitivity)'], '~ 0.3346',
                                     'PASS' if 0.28 < ks['Avg UACI (Key Sensitivity)'] < 0.40
                                     else 'FAIL'))
                summary_data.append(('Differential - NPCR',
                                     da['Avg NPCR (Differential)'], '> 0.99',
                                     'PASS' if da['Avg NPCR (Differential)'] > 0.99
                                     else 'FAIL'))
                summary_data.append(('Differential - UACI',
                                     da['Avg UACI (Differential)'], '~ 0.3346',
                                     'PASS' if 0.28 < da['Avg UACI (Differential)'] < 0.40
                                     else 'FAIL'))
                summary_data.append(('Avalanche Effect',
                                     f"{ae['Avalanche (%)']:.2f}%", '~ 50%',
                                     'PASS' if 40 < ae['Avalanche (%)'] < 60
                                     else 'FAIL'))
                summary_data.append(('NIST Frequency Test',
                                     ar['frequency']['p_value'], 'p > 0.01',
                                     ar['frequency']['result']))
                summary_data.append(('NIST Runs Test',
                                     ar['runs']['p_value'], 'p > 0.01',
                                     ar['runs']['result']))
                sc_val = list(ar['serial_corr'].values())[0]
                summary_data.append(('Serial Correlation',
                                     sc_val, '~ 0.0',
                                     'PASS' if abs(sc_val) < 0.05 else 'FAIL'))
                summary_data.append(('Known-Plaintext Resistance',
                                     kp['Uniqueness Ratio'], '1.0',
                                     'PASS' if kp['All Different'] else 'FAIL'))

                summary_df = pd.DataFrame(summary_data,
                                           columns=['Test', 'Value', 'Ideal',
                                                    'Result'])
                st.dataframe(summary_df, use_container_width=True, hide_index=True)

                pass_count = sum(1 for _, _, _, r in summary_data if r == 'PASS')
                total_tests = len(summary_data)
                st.write(f"**Overall: {pass_count}/{total_tests} tests PASSED**")
                if pass_count == total_tests:
                    st.success("All attack resistance tests PASSED!")
                elif pass_count >= total_tests * 0.7:
                    st.warning(f"{total_tests - pass_count} test(s) need attention.")
                else:
                    st.error(f"{total_tests - pass_count} test(s) FAILED.")

                csv_summary = summary_df.to_csv(index=False)
                st.download_button("Download Attack Summary CSV",
                                    data=csv_summary,
                                    file_name="quantum_ascon_attack_resistance.csv",
                                    mime="text/csv")
        else:
            st.info("Encrypt text in Tab 1 first to run attack resistance analysis.")

    else:
        # ---- IMAGE ATTACK RESISTANCE ----
        if (st.session_state.original_image is not None and
                st.session_state.encrypted_image_data is not None):

            method_attack_img = st.session_state.image_method or 'ascon_dna'

            if st.button("Run Attack Resistance Tests (Image)", type="primary",
                          use_container_width=True, key="attack_img_btn"):
                st.info("Running comprehensive attack tests on image... "
                        "This may take a while for large images.")

                progress_bar = st.progress(0, text="Starting image attack tests...")
                img_arr = st.session_state.original_image

                # 1. Key Sensitivity
                progress_bar.progress(0.1, text="1/9 Key Sensitivity (Image)...")
                ks = qac.key_sensitivity_analysis(
                    img_arr, user_key, alpha, beta,
                    x0, y0, z0, num_steps, method_attack_img,
                    is_image=True, num_tests=3)

                # 2. Differential
                progress_bar.progress(0.2,
                                      text="2/9 Differential Attack (Image)...")
                da = qac.differential_attack_resistance(
                    img_arr, user_key, alpha, beta,
                    x0, y0, z0, num_steps, method_attack_img,
                    is_image=True, num_tests=3)

                # 3. Avalanche
                progress_bar.progress(0.35, text="3/9 Avalanche Effect Test...")
                ae = qac.avalanche_effect_test(
                    user_key, alpha, beta, x0, y0, z0, num_steps,
                    method_attack_img)

                # 4. NIST Frequency
                progress_bar.progress(0.45, text="4/9 NIST Frequency Test...")
                cipher_bytes = [int(v) % 256
                                for v in st.session_state.encrypted_image_data]
                ft = qac.frequency_test(cipher_bytes)

                # 5. NIST Runs
                progress_bar.progress(0.55, text="5/9 NIST Runs Test...")
                rt = qac.runs_test(cipher_bytes)

                # 6. Serial Correlation
                progress_bar.progress(0.65, text="6/9 Serial Correlation Test...")
                sc = qac.serial_correlation_test(cipher_bytes, lag=1)

                # 7. Block Entropy
                progress_bar.progress(0.75, text="7/9 Block Entropy Analysis...")
                be = qac.information_entropy_per_block(cipher_bytes)

                # 8. Known-Plaintext
                progress_bar.progress(0.85,
                                      text="8/9 Known-Plaintext Resistance...")
                kp = qac.known_plaintext_resistance(
                    user_key, alpha, beta, x0, y0, z0, num_steps,
                    method_attack_img)

                # 9. Key Space
                progress_bar.progress(0.95, text="9/9 Key Space Analysis...")
                kspace = qac.calc_key_space()

                progress_bar.progress(1.0, text="All image attack tests complete!")

                st.session_state['attack_results_image'] = {
                    'key_sensitivity': ks,
                    'differential': da,
                    'avalanche': ae,
                    'frequency': ft,
                    'runs': rt,
                    'serial_corr': sc,
                    'block_entropy': be,
                    'known_plaintext': kp,
                    'key_space': kspace,
                }

            # Display image attack results
            if ('attack_results_image' in st.session_state and
                    st.session_state['attack_results_image']):
                ar = st.session_state['attack_results_image']

                # --- KEY SENSITIVITY ---
                st.subheader("1. Key Sensitivity Analysis")
                st.markdown("*Tiny perturbation in quantum map initial conditions "
                            "and measuring encrypted image change*")
                ks = ar['key_sensitivity']
                c1, c2, c3 = st.columns(3)
                c1.metric("Avg NPCR",
                          f"{ks['Avg NPCR (Key Sensitivity)']:.6f}",
                          help="Ideal: > 0.99")
                c2.metric("Avg UACI",
                          f"{ks['Avg UACI (Key Sensitivity)']:.6f}",
                          help="Ideal: ~ 0.3346")
                c3.metric("Avg Hamming",
                          f"{ks['Avg Hamming (Key Sensitivity)']:.6f}",
                          help="Ideal: ~ 0.5")

                if 'details' in ks:
                    ks_df = pd.DataFrame(ks['details'])
                    st.dataframe(ks_df, use_container_width=True, hide_index=True)

                # --- DIFFERENTIAL ATTACK ---
                st.subheader("2. Differential Attack Resistance")
                st.markdown("*Changing 1 pixel in image and measuring "
                            "encrypted image change*")
                da = ar['differential']
                c1, c2, c3 = st.columns(3)
                c1.metric("Avg NPCR",
                          f"{da['Avg NPCR (Differential)']:.6f}",
                          help="Ideal: > 0.99")
                c2.metric("Avg UACI",
                          f"{da['Avg UACI (Differential)']:.6f}",
                          help="Ideal: ~ 0.3346")
                c3.metric("Avg Hamming",
                          f"{da['Avg Hamming (Differential)']:.6f}",
                          help="Ideal: ~ 0.5")

                if 'details' in da:
                    da_df = pd.DataFrame(da['details'])
                    st.dataframe(da_df, use_container_width=True, hide_index=True)

                # --- AVALANCHE ---
                st.subheader("3. Avalanche Effect")
                st.markdown("*Flipping 1 bit in a block and measuring "
                            "bit-level change (ideal: 50%)*")
                ae = ar['avalanche']
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Avg Bits Changed",
                          f"{ae['Avg Bits Changed']:.2f}/{len(ae.get('bit_changes', []))}")
                c2.metric("Avalanche %", f"{ae['Avalanche (%)']:.2f}%",
                          help="Ideal: 50%")
                c3.metric("Min Bits", str(ae['Min Bits Changed']))
                c4.metric("Max Bits", str(ae['Max Bits Changed']))

                if 'bit_changes' in ae:
                    st.write("**Bit Changes Distribution**")
                    bit_df = pd.DataFrame({
                        'Bit Position': range(len(ae['bit_changes'])),
                        'Bits Changed': ae['bit_changes']
                    })
                    st.bar_chart(bit_df.set_index('Bit Position'))

                # --- NIST TESTS ---
                st.subheader("4. NIST Randomness Tests")
                col_nist1, col_nist2 = st.columns(2)
                with col_nist1:
                    ft = ar['frequency']
                    st.markdown("**Frequency (Monobit) Test**")
                    result_color = "green" if ft['result'] == 'PASS' else "red"
                    st.markdown(
                        f"Result: :{result_color}[**{ft['result']}**]")
                    st.write(f"p-value: {ft['p_value']:.6f} (threshold: > 0.01)")
                    st.write(f"S_obs: {ft['S_obs']:.6f}")

                with col_nist2:
                    rt = ar['runs']
                    st.markdown("**Runs Test**")
                    result_color = "green" if rt['result'] == 'PASS' else "red"
                    st.markdown(
                        f"Result: :{result_color}[**{rt['result']}**]")
                    st.write(f"p-value: {rt['p_value']:.6f} (threshold: > 0.01)")
                    st.write(f"V_obs: {rt['V_obs']}, pi: {rt['pi']:.6f}")

                # --- SERIAL CORRELATION ---
                st.subheader("5. Serial Correlation")
                st.markdown("*Correlation between consecutive bytes (ideal: 0.0)*")
                sc = ar['serial_corr']
                for key, val in sc.items():
                    st.metric(key, f"{val:.6f}", help="Ideal: close to 0.0")

                # --- BLOCK ENTROPY ---
                st.subheader("6. Per-Block Entropy")
                st.markdown("*Local randomness per 8-byte block*")
                be = ar['block_entropy']
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Avg Block Entropy", f"{be['Avg Block Entropy']:.4f}")
                c2.metric("Min Block Entropy", f"{be['Min Block Entropy']:.4f}")
                c3.metric("Max Block Entropy", f"{be['Max Block Entropy']:.4f}")
                c4.metric("Std Block Entropy", f"{be['Std Block Entropy']:.4f}")

                # --- KNOWN-PLAINTEXT ---
                st.subheader("7. Known-Plaintext Resistance")
                st.markdown("*Identical plaintext blocks should produce unique "
                            "ciphertext blocks*")
                kp = ar['known_plaintext']
                c1, c2, c3 = st.columns(3)
                c1.metric("Total Blocks",
                          str(kp['Total Identical Plaintext Blocks']))
                c2.metric("Unique Cipher Blocks",
                          str(kp['Unique Ciphertext Blocks']))
                all_diff = kp['All Different']
                c3.metric("All Different", "YES" if all_diff else "NO")
                if all_diff:
                    st.success("All identical plaintext blocks produced unique "
                               "ciphertext blocks!")
                else:
                    st.warning(f"Uniqueness Ratio: {kp['Uniqueness Ratio']:.6f}")

                # --- KEY SPACE ---
                st.subheader("8. Key Space Analysis")
                kspace = ar['key_space']
                kspace_df = pd.DataFrame(list(kspace.items()),
                                          columns=['Component', 'Value'])
                st.dataframe(kspace_df, use_container_width=True, hide_index=True)

                # --- SUMMARY TABLE ---
                st.divider()
                st.subheader("Attack Resistance Summary")
                summary_data = []
                summary_data.append(('Key Sensitivity - NPCR',
                                     ks['Avg NPCR (Key Sensitivity)'], '> 0.99',
                                     'PASS' if ks['Avg NPCR (Key Sensitivity)'] > 0.99
                                     else 'FAIL'))
                summary_data.append(('Key Sensitivity - UACI',
                                     ks['Avg UACI (Key Sensitivity)'], '~ 0.3346',
                                     'PASS' if 0.28 < ks['Avg UACI (Key Sensitivity)'] < 0.40
                                     else 'FAIL'))
                summary_data.append(('Differential - NPCR',
                                     da['Avg NPCR (Differential)'], '> 0.99',
                                     'PASS' if da['Avg NPCR (Differential)'] > 0.99
                                     else 'FAIL'))
                summary_data.append(('Differential - UACI',
                                     da['Avg UACI (Differential)'], '~ 0.3346',
                                     'PASS' if 0.28 < da['Avg UACI (Differential)'] < 0.40
                                     else 'FAIL'))
                summary_data.append(('Avalanche Effect',
                                     f"{ae['Avalanche (%)']:.2f}%", '~ 50%',
                                     'PASS' if 40 < ae['Avalanche (%)'] < 60
                                     else 'FAIL'))
                summary_data.append(('NIST Frequency Test',
                                     ar['frequency']['p_value'], 'p > 0.01',
                                     ar['frequency']['result']))
                summary_data.append(('NIST Runs Test',
                                     ar['runs']['p_value'], 'p > 0.01',
                                     ar['runs']['result']))
                sc_val = list(ar['serial_corr'].values())[0]
                summary_data.append(('Serial Correlation',
                                     sc_val, '~ 0.0',
                                     'PASS' if abs(sc_val) < 0.05 else 'FAIL'))
                summary_data.append(('Known-Plaintext Resistance',
                                     kp['Uniqueness Ratio'], '1.0',
                                     'PASS' if kp['All Different'] else 'FAIL'))

                summary_df = pd.DataFrame(summary_data,
                                           columns=['Test', 'Value', 'Ideal',
                                                    'Result'])
                st.dataframe(summary_df, use_container_width=True, hide_index=True)

                pass_count = sum(1 for _, _, _, r in summary_data if r == 'PASS')
                total_tests = len(summary_data)
                st.write(f"**Overall: {pass_count}/{total_tests} tests PASSED**")
                if pass_count == total_tests:
                    st.success("All attack resistance tests PASSED!")
                elif pass_count >= total_tests * 0.7:
                    st.warning(f"{total_tests - pass_count} test(s) need attention.")
                else:
                    st.error(f"{total_tests - pass_count} test(s) FAILED.")

                csv_summary = summary_df.to_csv(index=False)
                st.download_button("Download Attack Summary CSV",
                                    data=csv_summary,
                                    file_name="quantum_ascon_image_attack_resistance.csv",
                                    mime="text/csv")
        else:
            st.info("Encrypt an image in Tab 1 first to run attack "
                    "resistance analysis.")


# ============================================================
# Tab 6: Quantum Map Visualization
# ============================================================
with tab6:
    st.header("3D Quantum Logistic Map Visualization")

    # --- Equations ---
    st.subheader("3D Quantum Logistic Map Equations")
    st.latex(r"""
    \begin{cases}
    x_{n+1} = \alpha \cdot x_n (1 - x_n) + \beta \cdot y_n^2 \\[6pt]
    y_{n+1} = \alpha \cdot y_n (1 - y_n) + \beta \cdot z_n^2 \\[6pt]
    z_{n+1} = \alpha \cdot z_n (1 - z_n) + \beta \cdot x_n^2
    \end{cases}
    """)
    st.markdown(r"**Parameters:** $\alpha = 3.78$, $\beta = 0.15$, "
                r"$(x_0, y_0, z_0) = (0.45, 0.12, 0.13)$")
    st.markdown(r"**Byte Extraction:** "
                r"$b = \lfloor v \times 10^{14} \rfloor \mod 256$")

    st.divider()

    if (st.session_state.quantum_xs is not None and
            st.session_state.quantum_ys is not None and
            st.session_state.quantum_zs is not None):

        xs = st.session_state.quantum_xs
        ys = st.session_state.quantum_ys
        zs = st.session_state.quantum_zs

        col_viz1, col_viz2 = st.columns(2)

        with col_viz1:
            # 3D Attractor Plot
            st.subheader("3D Quantum Attractor")
            fig_3d = plt.figure(figsize=(8, 6), dpi=150)
            ax = fig_3d.add_subplot(111, projection='3d')
            ax.plot(xs[1:], ys[1:], zs[1:], lw=0.5, color='#2196F3', alpha=0.8)
            ax.set_xlabel('X', fontsize=10)
            ax.set_ylabel('Y', fontsize=10)
            ax.set_zlabel('Z', fontsize=10)
            ax.set_title('3D Quantum Logistic Map Attractor', fontsize=12,
                          fontweight='bold')
            ax.view_init(elev=25, azim=135)
            plt.tight_layout()
            st.pyplot(fig_3d)
            plt.close(fig_3d)

        with col_viz2:
            # Chaotic Bytes Distribution
            st.subheader("Chaotic Bytes Distribution")
            if st.session_state.chaotic_bytes is not None:
                cb = st.session_state.chaotic_bytes
                n_show_bytes = min(3000, len(cb))
                fig_hist = plt.figure(figsize=(8, 6), dpi=150)
                plt.hist(cb[:n_show_bytes], bins=256, range=(0, 256),
                         color='#FF9800', alpha=0.8, edgecolor='none')
                plt.xlabel('Byte Value (0-255)', fontsize=10)
                plt.ylabel('Frequency', fontsize=10)
                plt.title(f'Chaotic Bytes Distribution (first {n_show_bytes})',
                          fontsize=12, fontweight='bold')
                plt.grid(True, alpha=0.3, axis='y')
                plt.tight_layout()
                st.pyplot(fig_hist)
                plt.close(fig_hist)
            else:
                st.info("Generate quantum sequence to see byte distribution.")

        # Phase Planes
        st.subheader("Phase Planes")
        col_pp1, col_pp2, col_pp3 = st.columns(3)

        with col_pp1:
            fig_xy = plt.figure(figsize=(7, 5), dpi=150)
            plt.scatter(xs[1:], ys[1:], s=0.1, color='#E91E63', alpha=0.5)
            plt.xlabel('X', fontsize=10)
            plt.ylabel('Y', fontsize=10)
            plt.title('X-Y Phase Plane', fontsize=12, fontweight='bold')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            st.pyplot(fig_xy)
            plt.close(fig_xy)

        with col_pp2:
            fig_xz = plt.figure(figsize=(7, 5), dpi=150)
            plt.scatter(xs[1:], zs[1:], s=0.1, color='#4CAF50', alpha=0.5)
            plt.xlabel('X', fontsize=10)
            plt.ylabel('Z', fontsize=10)
            plt.title('X-Z Phase Plane', fontsize=12, fontweight='bold')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            st.pyplot(fig_xz)
            plt.close(fig_xz)

        with col_pp3:
            fig_yz = plt.figure(figsize=(7, 5), dpi=150)
            plt.scatter(ys[1:], zs[1:], s=0.1, color='#FF9800', alpha=0.5)
            plt.xlabel('Y', fontsize=10)
            plt.ylabel('Z', fontsize=10)
            plt.title('Y-Z Phase Plane', fontsize=12, fontweight='bold')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            st.pyplot(fig_yz)
            plt.close(fig_yz)

        # Time Series
        st.subheader("Time Series")
        n_show = min(2000, len(xs) - 1)
        t_vals = np.arange(n_show)

        fig_ts_x = plt.figure(figsize=(14, 3), dpi=150)
        plt.plot(t_vals, xs[1:n_show + 1], lw=0.5, color='#2196F3')
        plt.xlabel('Time Step', fontsize=9)
        plt.ylabel('X', fontsize=9)
        plt.title('Quantum Map: X(t) Time Series', fontsize=11, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig_ts_x)
        plt.close(fig_ts_x)

        fig_ts_y = plt.figure(figsize=(14, 3), dpi=150)
        plt.plot(t_vals, ys[1:n_show + 1], lw=0.5, color='#E91E63')
        plt.xlabel('Time Step', fontsize=9)
        plt.ylabel('Y', fontsize=9)
        plt.title('Quantum Map: Y(t) Time Series', fontsize=11, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig_ts_y)
        plt.close(fig_ts_y)

        fig_ts_z = plt.figure(figsize=(14, 3), dpi=150)
        plt.plot(t_vals, zs[1:n_show + 1], lw=0.5, color='#4CAF50')
        plt.xlabel('Time Step', fontsize=9)
        plt.ylabel('Z', fontsize=9)
        plt.title('Quantum Map: Z(t) Time Series', fontsize=11, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig_ts_z)
        plt.close(fig_ts_z)

        # Sensitivity Analysis
        st.subheader("Sensitivity to Initial Conditions")
        st.markdown("*Comparing two trajectories with x0 and x0 + 1e-14*")

        perturbation = 1e-14
        x0_perturbed = x0 + perturbation
        _, xs2, ys2, zs2 = qac.quantum_logistic_3d(
            x0_perturbed, y0, z0, alpha, beta, num_steps
        )

        n_sens = min(2000, len(xs) - 1, len(xs2) - 1)
        t_sens = np.arange(n_sens)

        fig_sens_x = plt.figure(figsize=(14, 4), dpi=150)
        plt.plot(t_sens, np.abs(xs[1:n_sens + 1] - xs2[1:n_sens + 1]),
                 lw=0.8, color='#F44336')
        plt.xlabel('Time Step', fontsize=10)
        plt.ylabel('|X - X\'|', fontsize=10)
        plt.title(f'X Trajectory Difference (perturbation = {perturbation:.0e})',
                  fontsize=12, fontweight='bold')
        plt.yscale('log')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig_sens_x)
        plt.close(fig_sens_x)

        fig_sens_y = plt.figure(figsize=(14, 4), dpi=150)
        plt.plot(t_sens, np.abs(ys[1:n_sens + 1] - ys2[1:n_sens + 1]),
                 lw=0.8, color='#9C27B0')
        plt.xlabel('Time Step', fontsize=10)
        plt.ylabel('|Y - Y\'|', fontsize=10)
        plt.title(f'Y Trajectory Difference (perturbation = {perturbation:.0e})',
                  fontsize=12, fontweight='bold')
        plt.yscale('log')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig_sens_y)
        plt.close(fig_sens_y)

        fig_sens_z = plt.figure(figsize=(14, 4), dpi=150)
        plt.plot(t_sens, np.abs(zs[1:n_sens + 1] - zs2[1:n_sens + 1]),
                 lw=0.8, color='#009688')
        plt.xlabel('Time Step', fontsize=10)
        plt.ylabel('|Z - Z\'|', fontsize=10)
        plt.title(f'Z Trajectory Difference (perturbation = {perturbation:.0e})',
                  fontsize=12, fontweight='bold')
        plt.yscale('log')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig_sens_z)
        plt.close(fig_sens_z)

    else:
        st.info("Generate the quantum sequence from the sidebar or encrypt data "
                "in Tab 1 to see visualizations.")


# ============================================================
# Footer
# ============================================================
st.divider()
st.markdown("""
**Quantum-Ascon-DNA Cipher** | Ascon-128 AEAD (128-bit key, 128-bit tag)
| 3D Quantum Logistic Map | DNA Dynamic Permutation (7-step pipeline)
| SHA-256 Key Derivation | Text & Image Support
""")
