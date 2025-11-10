from PyQt5 import QtWidgets
from load_ventana_principal import Load_ventana_principal
import sys

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    ventana = Load_ventana_principal()
    ventana.show()
    sys.exit(app.exec_())
