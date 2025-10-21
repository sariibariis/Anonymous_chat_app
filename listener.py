import socket
import json
import threading
import base64
from crypto.rsa_crypto import decrypt_message
from crypto.keys import load_private_key, load_public_key
from cryptography.hazmat.primitives import serialization
from network.broadcast import broadcast_join_message

class ListenerThread(threading.Thread):
    def __init__(self, nickname=None, port=5000, callback=None):
        super().__init__(daemon=True)
        self.port = port
        self.callback = callback  # join/quit/message mesajı alınınca çağrılacak fonksiyon
        self.nickname = nickname  # Kendi adını sakla, WHOIS yanıtı için

    def run(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(('', self.port))

        print(f"🎧 Dinleyici başlatıldı - Port {self.port}")

        while True:
            try:
                data, addr = sock.recvfrom(4096)
                message = json.loads(data.decode('utf-8'))
                print(f"📥 Gelen mesaj: {message} from {addr}")

                msg_type = message.get("type")
                nickname = message.get("nickname")

                if msg_type == "join":
                    if self.callback:
                        self.callback(nickname, quit=False, raw_msg=message)

                elif msg_type == "quit":
                    if self.callback:
                        self.callback(nickname, quit=True, raw_msg=message)

                elif msg_type == "message" and "text" in message:
                    encrypted_text = message["text"]
                    try:
                        private_key = load_private_key()
                        decrypted_text = decrypt_message(private_key, encrypted_text)
                        print("📨 Çözülmüş mesaj:", decrypted_text)
                    except Exception as e:
                        print("🔐 Mesaj çözme hatası:", e)
                        decrypted_text = "[Şifre çözülemedi]"

                    if self.callback:
                        self.callback(nickname, decrypted_text, quit=False, raw_msg=message)

                elif msg_type == "whois":
                    # Kendini tanıt (join mesajını yeniden yayınla)
                    try:
                        if self.nickname is None:
                            print("❌ WHOIS isteği geldi ama nickname tanımsız.")
                            continue

                        public_key = load_public_key()
                        key_bytes = public_key.public_bytes(
                            encoding=serialization.Encoding.PEM,
                            format=serialization.PublicFormat.SubjectPublicKeyInfo
                        )
                        public_key_b64 = base64.b64encode(key_bytes).decode('utf-8')
                        broadcast_join_message(self.nickname, public_key_b64)
                        print("🔁 WHOIS cevabı olarak JOIN mesajı tekrar gönderildi.")
                    except Exception as e:
                        print("❌ WHOIS yanıtı hazırlanamadı:", e)

            except Exception as e:
                print("Dinleyici hatası:", e)