from PyQt5 import QtWidgets, uic, QtCore
from PyQt5.QtCore import QPropertyAnimation, QEasingCurve, QThread, pyqtSignal, pyqtSlot

## --------------------------------------------- ##
## Worker (hilo secundario)
## --------------------------------------------- ##
class LangChainWorker(QtCore.QObject):
    chain_1_result_ready = pyqtSignal(str)
    chain_error = pyqtSignal(str)

    def __init__(self, chain_1, chain_2, chain_3, chain_4, chain_5, chain_6, chain_7, chain_8):
        super().__init__()
        self.chain_1 = chain_1
        # (Los otros motores (2-8) son 'None', lo cual está bien)
    
    @pyqtSlot(dict)
    def run_chain_1(self, input_dict):
        try:
            if not self.chain_1:
                self.chain_error.emit("Motor 1 no está implementado.")
                return
            # Usamos .content, que es el estándar actual de LangChain
            respuesta = self.chain_1.invoke(input_dict)
            self.chain_1_result_ready.emit(respuesta.content) # type: ignore
        except Exception as e:
            self.chain_error.emit(f"Error en Motor 1: {e}")
    
## --------------------------------------------- ##
## CLASE DE LA VENTANA PRINCIPAL (MODIFICADA)    ##
## --------------------------------------------- ##
class LoadVentanaLangChain(QtWidgets.QDialog):
    
    trigger_chain_1 = pyqtSignal(dict)
    
    def __init__(self, 
                 chain_1, chain_2, chain_3, chain_4, 
                 chain_5, chain_6, chain_7, chain_8, 
                 parent=None):
        
        super().__init__(parent)
        uic.loadUi("interfaces/ventana_modelos_LangChain.ui", self)
        
        # --- Lógica de la ventana (sin bordes, cerrar, etc.) ---
        self.setWindowFlag(QtCore.Qt.FramelessWindowHint)
        self.setWindowOpacity(1)
        self.boton_salir.clicked.connect(self.cerrarVentana) # type: ignore
        self.boton_cerrar.clicked.connect(self.cerrarVentana) # type: ignore
        self.frame_superior.mouseMoveEvent = self.mover_ventana # type: ignore
        self.boton_menu.clicked.connect(self.mover_menu) # type: ignore
        self.ancho_menu_visible = 200
        
        ## ------------------------------------------ ##
        ## Deshabilitar botones 2-8 (Tu petición)   ##
        ## ------------------------------------------ ##
        self.boton_lc_2.setEnabled(False) # type: ignore
        self.boton_lc_3.setEnabled(False) # type: ignore
        self.boton_lc_4.setEnabled(False) # type: ignore
        self.boton_lc_5.setEnabled(False) # type: ignore
        self.boton_lc_6.setEnabled(False) # type: ignore
        self.boton_lc_7.setEnabled(False) # type: ignore
        self.boton_lc_8.setEnabled(False) # type: ignore
        
        ## ------------------------------------------ ##
        ## Configuración del Hilo y Worker            ##
        ## ------------------------------------------ ##
        
        self.thread = QThread()
        self.worker = LangChainWorker(
            chain_1, chain_2, chain_3, chain_4,
            chain_5, chain_6, chain_7, chain_8
        )
        self.worker.moveToThread(self.thread)
        self.worker.chain_error.connect(self.mostrar_error_generico)
        
        # --- Conexiones para Chain 1 (La única funcional) ---
        self.trigger_chain_1.connect(self.worker.run_chain_1)
        self.worker.chain_1_result_ready.connect(self.mostrar_respuesta_lc_1)
        
        self.thread.start()
        
        # --- Conexiones de botones ---
        # Solo conectamos el botón de la página 1
        self.boton_lc_1.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.page_lc_1)) # type: ignore
        
        # --- Conexiones de botones "Enviar" ---
        # Solo conectamos el botón "Enviar" de la página 1
        self.btn_enviar_lc_1.clicked.connect(self.logica_enviar_lc_1) # type: ignore
        
        # Conectar "Enter" para el primero
        self.input_lc_1.returnPressed.connect(self.logica_enviar_lc_1) # type: ignore
            
            
    # --- Lógica de los botones ---

    def logica_enviar_lc_1(self):
        texto_tema = self.input_lc_1.text() # type: ignore
        if not texto_tema:
            return
        self.output_lc_1.setText("Procesando...") # type: ignore
        self.trigger_chain_1.emit({"tema": texto_tema})

    ## ------------------------------------------ ##
    ## Slots para recibir resultados (Solo 1)     ##
    ## ------------------------------------------ ##
    
    @pyqtSlot(str)
    def mostrar_respuesta_lc_1(self, respuesta_content):
        self.output_lc_1.setText(respuesta_content) # type: ignore
            
    @pyqtSlot(str)
    def mostrar_error_generico(self, error_msg):
        # Mostrar el error solo en la página 1, ya que es la única activa
        self.output_lc_1.append(f"<font color='red'><b>Error:</b> {error_msg}</font>") # type: ignore
        

    # --- Funciones para mover ventana y menú (sin cambios) ---
    def mousePressEvent(self, event): # type: ignore
        self.clickPosition = event.globalPos() # type: ignore
        
    def mover_ventana(self, event): # type: ignore
        if self.isMaximized() == False:     
            if event.buttons() == QtCore.Qt.LeftButton: # type: ignore
                self.move(self.pos() + event.globalPos() - self.clickPosition) # type: ignore
                self.clickPosition = event.globalPos() # type: ignore
                event.accept() # type: ignore
    
    def mover_menu(self): # type: ignore
        width = self.frame_lateral.maximumWidth() # type: ignore
        
        if width == 0:
            extender = self.ancho_menu_visible
            self.boton_menu.setText("Ocultar") # type: ignore
        else:
            extender = 0
            self.boton_menu.setText("Menú") # type: ignore
            
        self.animacion = QtCore.QPropertyAnimation(self.frame_lateral, b'maximumWidth') # type: ignore
        self.animacion.setDuration(300)
        self.animacion.setStartValue(width)
        self.animacion.setEndValue(extender)
        self.animacion.setEasingCurve(QtCore.QEasingCurve.InOutQuart)
        self.animacion.start()

    def cerrarVentana(self):
        if hasattr(self, 'thread'): # type: ignore
            self.thread.quit() # type: ignore
            self.thread.wait() # type: ignore
        self.close()