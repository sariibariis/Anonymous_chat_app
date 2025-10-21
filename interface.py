import os
import base64

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLineEdit, QPushButton, QListWidget,
    QMenuBar, QMenu, QAction, QMessageBox, QInputDialog
)
import base64
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

from crypto.keys import generate_rsa_keys
from network.broadcast import broadcast_join_message, broadcast_quit_message, broadcast_chat_message
from network.listener import ListenerThread
from crypto.rsa_crypto import deserialize_public_key

# Global kullanıcı listesi (nickname → public key)
active_users = {}

class ChatWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Anonymous Chat")
        self.setGeometry(100, 100, 800, 600)
        self.nickname = None
        self.active_users = {}  # local user listesi


        # Dinleyici thread

        # Ana widget ve layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # Menü çubuğu
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("File")
        help_menu = menu_bar.addMenu("Help")

        self.generate_keys_action = QAction("Generate Keys", self)
        self.generate_keys_action.triggered.connect(self.handle_generate_keys)

        self.connect_action = QAction("Connect to Network", self)
        self.connect_action.triggered.connect(self.handle_connect)

        self.disconnect_action = QAction("Disconnect", self)
        self.disconnect_action.triggered.connect(self.handle_disconnect)

        self.exit_action = QAction("Exit", self)
        self.exit_action.triggered.connect(self.close)

        self.about_action = QAction("About", self)
        

        file_menu.addAction(self.generate_keys_action)
        file_menu.addAction(self.connect_action)
        file_menu.addAction(self.disconnect_action)
        file_menu.addSeparator()
        file_menu.addAction(self.exit_action)

        help_menu.addAction(self.about_action)

        # Chat ve kullanıcı listesi
        mid_layout = QHBoxLayout()
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)

        self.user_list = QListWidget()
        self.user_list.setFixedWidth(200)

        mid_layout.addWidget(self.chat_display)
        mid_layout.addWidget(self.user_list)

        # Mesaj gönderme alanı
        bottom_layout = QHBoxLayout()
        self.message_input = QLineEdit()
        self.send_button = QPushButton("Send")
        self.send_button.clicked.connect(self.handle_send_message)

        bottom_layout.addWidget(self.message_input)
        bottom_layout.addWidget(self.send_button)

        # Layout'ları birleştir
        main_layout.addLayout(mid_layout)
        main_layout.addLayout(bottom_layout)

    def handle_generate_keys(self):
        generate_rsa_keys()
        QMessageBox.information(self, "Keys Generated", "RSA anahtar çifti başarıyla oluşturuldu.\nKaydedilen klasör: data/keys")

    def handle_connect(self):
            if self.nickname is not None:
                QMessageBox.warning(self, "Zaten Bağlısınız", f"Zaten '{self.nickname}' olarak ağa bağlısınız.")
                return

            nickname, ok = QInputDialog.getText(self, "Connect to Network", "Enter your nickname:")
            if ok and nickname:
                key_path = "data/keys/public_key.pem"
                if not os.path.exists(key_path):
                    QMessageBox.warning(self, "Key Error", "Public key bulunamadı. Lütfen önce Generate Keys seçin.")
                    return

                try:
                    import base64
                    with open(key_path, "rb") as f:
                        public_key_bytes = f.read()
                        public_key_b64 = base64.b64encode(public_key_bytes).decode("utf-8")
                except Exception as e:
                    QMessageBox.critical(self, "Encoding Error", f"Anahtar okunamadı:\n{e}")
                    return

                # JOIN mesajı gönder
                broadcast_join_message(nickname, public_key_b64)
                self.nickname = nickname

                # Listener thread'i başlat (nickname ile)
                from network.listener import ListenerThread
                self.listener_thread = ListenerThread(nickname=self.nickname, callback=self.handle_incoming_event)
                self.listener_thread.start()

                # WHOIS isteği gönder
                from network.broadcast import broadcast_whois_request
                import threading
                threading.Thread(target=broadcast_whois_request, daemon=True).start()

                QMessageBox.information(self, "Connected", f"{nickname} olarak ağa katıldınız.")
            else:
                QMessageBox.information(self, "Cancelled", "Bağlantı iptal edildi.")


    def handle_disconnect(self):
        if self.nickname is None:
            QMessageBox.information(self, "Zaten Bağlı Değilsiniz", "Ağa zaten bağlı değilsiniz.")
            return

        broadcast_quit_message(self.nickname)
        QMessageBox.information(self, "Disconnected", f"{self.nickname} olarak ağdan ayrıldınız.")
        self.nickname = None

    def handle_send_message(self):
        if self.nickname is None:
            QMessageBox.warning(self, "Bağlantı Yok", "Mesaj göndermek için önce ağa bağlanmalısınız.")
            return

        text = self.message_input.text().strip()
        if not text:
            return
        
        self.chat_display.append(f"<b>{self.nickname}:</b> {text}")


        broadcast_chat_message(self.nickname, text, self.active_users)
        self.message_input.clear()

    def handle_incoming_event(self, nickname, text=None, quit=False, raw_msg=None):
            
            print("🧠 active_users:", list(active_users.keys()))
            print("📥 raw_msg:", raw_msg)

            if quit:
                active_users.pop(nickname, None)
                for i in range(self.user_list.count()):
                    if self.user_list.item(i).text() == nickname:
                        self.user_list.takeItem(i)
                        break
                self.chat_display.append(f"<i>{nickname} ayrıldı.</i>")
                return

            # 🛠 PUBLIC KEY KONTROLÜ ÖNCE
            if raw_msg and raw_msg.get("public_key"):
                public_key_b64 = raw_msg["public_key"]
                print("🔍 public_key_b64 değeri:", public_key_b64)
                try:
                    key_bytes = base64.b64decode(public_key_b64.encode("utf-8"))
                    public_key = serialization.load_pem_public_key(
                        key_bytes,
                        backend=default_backend()
                    )
                    self.active_users[nickname] = public_key

                    if nickname not in [self.user_list.item(i).text() for i in range(self.user_list.count())]:
                        self.user_list.addItem(nickname)
                    self.chat_display.append(f"<i>{nickname} ağa katıldı.</i>")
                    print(f"✅ Public key başarıyla eklendi: {nickname}")
                except Exception as e:
                    print("🔐 Public key ayrıştırılamadı:", e)
                return

            # 💬 Mesaj varsa göster
            if text:
                self.chat_display.append(f"<b>{nickname}:</b> {text}")



            def show_about(self):
                QMessageBox.information(self, "About", "Anonymous Chat Application\nDeveloped for CSE471 Term Project")


if __name__ == '__main__':
    app = QApplication([])
    window = ChatWindow()
    window.show()
    app.exec_()
