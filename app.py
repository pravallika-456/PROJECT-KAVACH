import streamlit as st
import os
import google.generativeai as genai
from dotenv import load_dotenv
from PIL import Image
import io

# Import your custom logic
from crypto_utils import encrypt_message, decrypt_message
from stego_utils import encode_image, decode_image

# Load Environment Variables
load_dotenv()

# Configure Gemini API
api_key = os.getenv("GOOGLE_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

# Page Setup
st.set_page_config(page_title="Project Kavach", layout="wide", page_icon="🛡️")

# Custom CSS for "Military/Dark" Look
st.markdown("""
    <style>
    .stApp {
        background-color: #0e1117;
    }
    .stTextInput > div > div > input {
        color: #00ff00;
        background-color: #262730;
    }
    .stTextArea > div > div > textarea {
        color: #00ff00;
        background-color: #262730;
    }
    h1, h2, h3 {
        color: #00ff00 !important;
        font-family: 'Courier New', Courier, monospace;
    }
    .stButton > button {
        background-color: #00ff00;
        color: black;
        font-weight: bold;
        border-radius: 5px;
        border: none;
    }
    </style>
    """, unsafe_allow_html=True)

# Header
st.title("🛡️ PROJECT KAVACH: Secure Comms")
st.markdown("**Status:** SYSTEM ONLINE | **Encryption:** AES-256 | **Steganography:** LSB Active")

# Tabs
tab1, tab2 = st.tabs(["🔒 ENCRYPT (SENDER)", "🔓 DECRYPT (RECEIVER)"])

# --- SENDER SIDE ---
with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("1. Message Intel")
        raw_msg = st.text_area("Enter Secret Battle Plan:", height=150)
        
        # --- GEMINI INTEGRATION (Mandatory Rule) ---
        if st.button("🤖 AI Enhance (Military Jargon)"):
            if not api_key or "YOUR_ACTUAL" in api_key:
                st.error("⚠️ Gemini API Key missing in .env file!")
            elif raw_msg:
                try:
                    with st.spinner("Contacting HQ (Gemini AI)..."):
                        model = genai.GenerativeModel('gemini-2.5-flash')
                        response = model.generate_content(
                            f"Rewrite the following message into strict military tactical jargon. Return ONLY the single best rewritten phrase. Do NOT provide a list or options. Message: '{raw_msg}'"
                        )
                        st.info(f"Original: {raw_msg}")
                        st.success("AI Refined Intel:")
                        st.code(response.text)
                        # Auto-fill not possible in Streamlit easily, user must copy-paste or we store in session state
                        st.session_state['refined_msg'] = response.text
                except Exception as e:
                    st.error(f"AI Link Failed: {e}")

        # Use refined message if available
        final_msg = st.text_area("Final Payload to Encrypt:", value=st.session_state.get('refined_msg', raw_msg))
        password = st.text_input("Encryption Password:", type="password", key="enc_pass")

    with col2:
        st.subheader("2. Cover Image")
        uploaded_file = st.file_uploader("Upload Dummy Image (PNG/JPG)", type=["png", "jpg", "jpeg"])
        
        if uploaded_file:
            input_image = Image.open(uploaded_file)
            st.image(input_image, caption="Original Cover Image", width=300)

    # EXECUTE
    st.divider()
    if st.button("🚀 ENCRYPT & HIDE DATA"):
        if not final_msg or not password or not uploaded_file:
            st.warning("⚠️ MISSING DATA: Ensure Message, Password, and Image are provided.")
        else:
            try:
                # 1. Encrypt Text
                encrypted_text = encrypt_message(final_msg, password)
                if not encrypted_text:
                    st.error("Encryption Failed!")
                    st.stop()
                
                # 2. Hide in Image
                stego_image = encode_image(input_image, encrypted_text)
                
                # 3. Prepare Download
                buf = io.BytesIO()
                stego_image.save(buf, format="PNG")
                byte_im = buf.getvalue()
                
                st.success("✅ MISSION ACCOMPLISHED: Data Hidden Successfully.")
                
                # Show Result
                st.image(stego_image, caption="Stego-Image (Contains Encrypted Data)", width=300)
                
                st.download_button(
                    label="⬇️ DOWNLOAD SECURE IMAGE",
                    data=byte_im,
                    file_name="secret_intel.png",
                    mime="image/png"
                )
            except Exception as e:
                st.error(f"System Failure: {e}")

# --- RECEIVER SIDE ---
with tab2:
    st.subheader("Decrypt Incoming Intel")
    
    col3, col4 = st.columns(2)
    with col3:
        decode_file = st.file_uploader("Upload Secured Image (PNG)", type=["png"])
    with col4:
        decrypt_pwd = st.text_input("Decryption Password:", type="password", key="dec_pass")
    
    if st.button("🔓 EXTRACT & DECRYPT"):
        if decode_file and decrypt_pwd:
            try:
                img = Image.open(decode_file)
                
                # 1. Extract Hidden Data
                hidden_data = decode_image(img)
                
                if hidden_data == "No Message Found":
                    st.error("❌ No hidden data detected in this image.")
                else:
                    # 2. Decrypt Logic
                    decrypted_msg = decrypt_message(hidden_data, decrypt_pwd)
                    
                    if decrypted_msg:
                        st.success("✅ ACCESS GRANTED. DECRYPTED INTEL:")
                        st.markdown(f"### {decrypted_msg}")
                    else:
                        st.error("⛔ ACCESS DENIED: Invalid Password.")
            except Exception as e:
                st.error("⛔ Error: File corrupted or not a valid Stego-Image.")