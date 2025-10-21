from PyQt5.QtWidgets import QApplication
import sys
from gui.interface import ChatWindow

def main():
    app = QApplication(sys.argv)
    window = ChatWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()

