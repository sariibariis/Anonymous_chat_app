import socket
import threading
import json

PORT = 5000
BROADCAST_IP = '255.255.255.255'  # veya subnet'e göre 192.168.1.255

# Kullanıcıdan nickname al
nickname = input("Kullanıcı adınızı girin: ")

# UDP soket kur
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind(('', PORT))

# Ağa katıldığını bildir
join_msg = {
    "type": "join",
    "nickname": nickname
}
sock.sendto(json.dumps(join_msg).encode('utf-8'), (BROADCAST_IP, PORT))

# Mesajları dinleyen thread
def listen():
    while True:
        try:
            data, addr = sock.recvfrom(4096)
            message = json.loads(data.decode('utf-8'))
            sender = message.get("nickname")
            text = message.get("text")
            mtype = message.get("type")

            if mtype == "message" and sender != nickname:
                print(f"\n{sender}: {text}")
            elif mtype == "join" and sender != nickname:
                print(f"\n📥 {sender} ağa katıldı")
            elif mtype == "quit" and sender != nickname:
                print(f"\n👋 {sender} ağdan ayrıldı")
        except Exception as e:
            print("[HATA] Dinleyici çöktü:", e)
            break

threading.Thread(target=listen, daemon=True).start()

# Kullanıcıdan mesaj al ve yayınla
try:
    while True:
        msg = input()
        if msg.lower() in ["quit", "exit"]:
            quit_msg = {
                "type": "quit",
                "nickname": nickname
            }
            sock.sendto(json.dumps(quit_msg).encode('utf-8'), (BROADCAST_IP, PORT))
            break

        chat_msg = {
            "type": "message",
            "nickname": nickname,
            "text": msg
        }
        sock.sendto(json.dumps(chat_msg).encode('utf-8'), (BROADCAST_IP, PORT))
except KeyboardInterrupt:
    print("\nÇıkılıyor...")
