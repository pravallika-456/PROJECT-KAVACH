from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
import base64

# Configuration
SALT = b'UR_SALT_HERE' 

def get_key(password):
    return PBKDF2(password, SALT, dkLen=32, count=1000000)

def encrypt_message(plain_text, password):
    try:
        key = get_key(password)
        iv = get_random_bytes(16)
        cipher = AES.new(key, AES.MODE_CBC, iv)
        ciphertext = cipher.encrypt(pad(plain_text.encode('utf-8'), AES.block_size))
        combined = iv + ciphertext
        return base64.b64encode(combined).decode('utf-8')
    except Exception as e:
        print(f"Encryption Error: {e}")
        return None

def decrypt_message(encrypted_text, password):
    try:
        encrypted_bytes = base64.b64decode(encrypted_text)
        iv = encrypted_bytes[:16]
        ciphertext = encrypted_bytes[16:]
        key = get_key(password)
        cipher = AES.new(key, AES.MODE_CBC, iv)
        decrypted = unpad(cipher.decrypt(ciphertext), AES.block_size)
        return decrypted.decode('utf-8')
    except Exception as e:
        return None
        