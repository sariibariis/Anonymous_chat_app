from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
import os
from cryptography.hazmat.backends import default_backend

KEY_DIR = "data/keys"
def load_private_key():
    path = os.path.join(KEY_DIR, "private_key.pem")
    with open(path, "rb") as f:
        key_data = f.read()
    return serialization.load_pem_private_key(
        key_data,
        password=None,
        backend=default_backend()
    )
 
def load_public_key():
    path = os.path.join(KEY_DIR, "public_key.pem")
    with open(path, "rb") as f:
        key_data = f.read()
    return serialization.load_pem_public_key(
        key_data,
        backend=default_backend()
    )

def generate_rsa_keys():
    # Anahtar çifti üret
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )

    public_key = private_key.public_key()

    # Dizin oluşturulmamışsa oluştur
    os.makedirs(KEY_DIR, exist_ok=True)

    # Private key'i kaydet
    with open(os.path.join(KEY_DIR, "private_key.pem"), "wb") as f:
        f.write(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

    # Public key'i kaydet
    with open(os.path.join(KEY_DIR, "public_key.pem"), "wb") as f:
        f.write(
            public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )

    print("✅ Anahtarlar başarıyla oluşturuldu ve kaydedildi.")

