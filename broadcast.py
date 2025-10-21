import socket
import json
 
from crypto.rsa_crypto import encrypt_message
from crypto.keys import load_public_key   
# Global kullanıcı → public key eşleşme tablosu
active_users = {}

import socket
import json

def broadcast_join_message(nickname, public_key_b64, port=5000):
    message = {
        "type": "join",
        "nickname": nickname,
        "public_key": public_key_b64  # base64 encoded PEM string
    }

    data = json.dumps(message).encode('utf-8')

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    broadcast_address = ('192.168.1.255', port)
    sock.sendto(data, broadcast_address)

    print("🔊 Join mesajı gönderildi:", message)


def broadcast_chat_message(nickname, text, active_users, port=5000):
    print("📤 Mesaj gönderilecek kullanıcılar:", list(active_users.keys()))

    for receiver_nickname, receiver_public_key in active_users.items():
        if receiver_nickname == nickname:
            continue  # Kendine gönderme

        try:
            encrypted_text = encrypt_message(receiver_public_key, text)
        except Exception as e:
            print(f"Şifreleme hatası ({receiver_nickname}):", e)
            continue

        message = {
            "type": "message",
            "nickname": nickname,
            "text": encrypted_text
        }

        data = json.dumps(message).encode('utf-8')
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        broadcast_address = ('192.168.1.255', port)
        sock.sendto(data, broadcast_address)
        print(f"✅ Şifreli mesaj gönderildi → {receiver_nickname}")





def broadcast_quit_message(nickname, port=5000):
    message = {
        "type": "quit",
        "nickname": nickname
    }

    data = json.dumps(message).encode('utf-8')

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    broadcast_address = ('192.168.1.255', port)  # kendi broadcast adresini yazmalısın
    sock.sendto(data, broadcast_address)

    print(f"👋 Quit mesajı gönderildi: {message}")
    
def broadcast_whois_request(port=5000):
    message = {
        "type": "whois",
    }

    data = json.dumps(message).encode('utf-8')

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    broadcast_address = ('192.168.1.255', port)
    sock.sendto(data, broadcast_address)

    print("🔍 WHOIS isteği gönderildi")





