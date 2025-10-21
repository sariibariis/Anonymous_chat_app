from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.backends import default_backend
import base64
import os

KEY_DIR = "data/keys"

# Mesajı public key ile şifrele (base64 string olarak döner)
def encrypt_message(public_key, message):
    encrypted = public_key.encrypt(
        message.encode("utf-8"),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return base64.b64encode(encrypted).decode("utf-8")

# Şifrelenmiş mesajı private key ile çöz
def decrypt_message(private_key, encrypted_message):
    encrypted_bytes = base64.b64decode(encrypted_message.encode("utf-8"))
    decrypted = private_key.decrypt(
        encrypted_bytes,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return decrypted.decode("utf-8")

# PEM formatındaki public key string’ini key nesnesine dönüştür
def deserialize_public_key(public_key_str):
    return serialization.load_pem_public_key(
        public_key_str.encode("utf-8"),
        backend=default_backend()
    )

# PEM formatındaki private key string’ini key nesnesine dönüştür
def deserialize_private_key(private_key_str):
    return serialization.load_pem_private_key(
        private_key_str.encode("utf-8"),
        password=None,
        backend=default_backend()
    )

# Dosyadan private key’i yükle
def load_private_key():
    path = os.path.join(KEY_DIR, "private_key.pem")
    with open(path, "rb") as f:
        private_key_data = f.read()
    return serialization.load_pem_private_key(
        private_key_data,
        password=None,
        backend=default_backend()
    )
