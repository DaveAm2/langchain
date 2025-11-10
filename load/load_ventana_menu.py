from PyQt5 import QtWidgets, uic
from load_ventana_modelos_basicos import Load_ventana_modelos_basicos


class Load_ventana_menu(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        # Cargar la interfaz UI
        uic.loadUi("interfaces/ventana_menu.ui", self)  # type: ignore
        # Maximizar la ventana
        self.showMaximized()

        # Crear la conexion para los eventos del menu
        self.actionBasicos.triggered.connect(self.abrirVentantaBasicos)  # type: ignore
        self.actionLangChain.triggered.connect(self.abrirVentanaLangchain)  # type: ignore
        self.actionSalir.triggered.connect(self.cerrarVentana)  # type: ignore

    def abrirVentanaBasicos(self):
        self.basicos = Load_ventana_modelos_basicos()
        self.basicos.exec_()

    def abrirVentanaLangchain(self):
        pass

    def cerrarVentana(self):
        self.close()
