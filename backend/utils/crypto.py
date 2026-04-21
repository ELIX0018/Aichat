import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
from config import settings
import json

def get_key():
    key = settings.SECRET_KEY.encode('utf-8')
    if len(key) < 32:
        key = key.ljust(32, b'0')
    elif len(key) > 32:
        key = key[:32]
    return key

def encrypt(data: dict) -> str:
    key = get_key()
    iv = b'1234567890123456'
    
    padder = padding.PKCS7(128).padder()
    padded_data = padder.update(json.dumps(data).encode('utf-8')) + padder.finalize()
    
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    encrypted = encryptor.update(padded_data) + encryptor.finalize()
    
    return base64.b64encode(encrypted).decode('utf-8')

def decrypt(encrypted_data: str) -> dict:
    key = get_key()
    iv = b'1234567890123456'
    
    encrypted = base64.b64decode(encrypted_data)
    
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    decrypted_padded = decryptor.update(encrypted) + decryptor.finalize()
    
    unpadder = padding.PKCS7(128).unpadder()
    decrypted = unpadder.update(decrypted_padded) + unpadder.finalize()
    
    return json.loads(decrypted.decode('utf-8'))
