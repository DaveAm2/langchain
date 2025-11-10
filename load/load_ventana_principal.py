from PyQt5 import QtWidgets, uic
from load_ventana_modelos_basicos import Load_ventana_modelos_basicos
from load_ventana_modelos_LangChain import LoadVentanaLangChain


class Load_ventana_principal(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("interfaces/ventana_principal.ui", self)  # type: ignore
        self.showMaximized()
        self.actionBasicos.triggered.connect(self.abrirventanabasico)  # type: ignore
        self.actionLangChain.triggered.connect(self.abrirventanalangchain)  # type: ignore
        self.actionSalir.triggered.connect(self.cerrarVentana)  # type: ignore

    def abrirventanabasico(self):
        self.basicos = Load_ventana_modelos_basicos()
        self.basicos.exec_()

    def cerrarVentana(self):
        self.close()

    def abrirventanalangchain(self):
        self.lchain = LoadVentanaLangChain()
        self.lchain.exec_()
