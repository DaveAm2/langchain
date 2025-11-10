"""from PyQt5 import QtWidgets, uic, QtCore
from PyQt5.QtCore import QPropertyAnimation


class Load_ventana_modelos_basicos(QtWidgets.QDialog):

    def __init__(self):
        super().__init__()
        # Cargar la interfaz gráfica
        uic.loadUi("interfaces/ventana_modelos_basicos.ui", self)  # type: ignore
        # Maximizar la ventana

        # Configurar contenedores
        self.setWindowFlag(QtCore.Qt.FramelessWindowHint) # type: ignore
        self.setWindowOpacity(1)
        # Cerrar ventana
        self.boton_cerrar.clicked.connect(self.cerrarVentana)  # type: ignore
        # Mover ventana
        self.frame_superior.mouseMoveEvent = self.mover_ventana # type: ignore
        # Menu lateral
        self.boton_menu.clicked.connect(self.mover_menu) # type: ignore

        #Botones para cambiar de página
        self.boton_prompt.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.page_prompt)) # type: ignore
        self.boton_memoria.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.page_memoria)) # type: ignore
        self.boton_chat.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.page_chat)) # type: ignore


    # 6.- mover ventana
    def mousePressEvent(self, event): # type: ignore
        self.clickPosition = event.globalPos() # type: ignore

    def mover_ventana(self, event): # type: ignore
        if self.isMaximized() == False:
            if event.buttons() == QtCore.Qt.LeftButton: # type: ignore
                self.move(self.pos() + event.globalPos() - self.clickPosition) # type: ignore
                self.clickPosition = event.globalPos() # type: ignore
                event.accept() # type: ignore

        if event.globalPos().y() <= 20: # type: ignore
            self.showMaximized()
        else:
            self.showNormal()

    #7.- Mover menú
    def mover_menu(self):
        if True:
            width = self.frame_lateral.width() # type: ignore
            widthb = self.boton_menu.width() # type: ignore
            normal = 0
            if width==0:
                extender = 200
                self.boton_menu.setText("Menú") # type: ignore
            else:
                extender = normal
                self.boton_menu.setText("") # type: ignore

            self.animacion = QPropertyAnimation(self.frame_lateral, b'minimumWidth') # type: ignore
            self.animacion.setDuration(300)
            self.animacion.setStartValue(width)
            self.animacion.setEndValue(extender)
            self.animacion.setEasingCurve(QtCore.QEasingCurve.InOutQuart) # type: ignore
            self.animacion.start()

            self.animacionb = QPropertyAnimation(self.boton_menu, b'minimumWidth') # type: ignore

            self.animacionb.setStartValue(width)
            self.animacionb.setEndValue(extender)
            self.animacionb.setEasingCurve(QtCore.QEasingCurve.InOutQuart) # type: ignore
            self.animacionb.start()
    def cerrarVentana(self):
        self.close()"""

from PyQt5 import QtWidgets, uic, QtCore
from PyQt5.QtCore import QPropertyAnimation, QThread, pyqtSignal, pyqtSlot

# Imports para LangChain y Google
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferMemory
from dotenv import load_dotenv
import os

class LlmWorker(QtCore.QObject):
    simple_result_ready = pyqtSignal(str)
    
    chat_result_ready = pyqtSignal(str)
    
    limited_chat_result_ready = pyqtSignal(str)
    chat_limit_reached = pyqtSignal(str)

    error_ocurrido = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.llm = None
        self.conversation = None
        
        self.limited_conversation = None
        self.interaction_count = 0
        self.INTERACTION_LIMIT = 3 # Límite de main_historial.py

    @pyqtSlot()
    def init_llm(self):
        """
        Inicializa los modelos LLM dentro del hilo del worker.
        """
        try:
            load_dotenv()
            self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7)
            
            # --- Configuración para page_memoria ---
            chat_memory = ConversationBufferMemory()
            self.conversation = ConversationChain(
                llm=self.llm,
                memory=chat_memory,
                verbose=False
            )
            
            # --- Configuración para page_chat (historial limitado) ---
            limited_chat_memory = ConversationBufferMemory()
            self.limited_conversation = ConversationChain(
                llm=self.llm,
                memory=limited_chat_memory,
                verbose=False
            )
            
        except Exception as e:
            self.error_ocurrido.emit(f"Error al inicializar LLM: {e}")

    @pyqtSlot(str)
    def run_simple_prompt(self, prompt_texto):
        """ Ejecuta el prompt simple (page_prompt) """
        if not self.llm:
            self.error_ocurrido.emit("LLM no inicializado.")
            return
        try:
            respuesta = self.llm.invoke(prompt_texto)
            self.simple_result_ready.emit(respuesta.text()) 
        except Exception as e:
            self.error_ocurrido.emit(f"Error en API: {e}")

    @pyqtSlot(str)
    def run_chat_memory(self, mensaje):
        """ Ejecuta el chat con memoria infinita (page_memoria) """
        if not self.conversation:
            self.error_ocurrido.emit("Chat no inicializado.")
            return
        try:
            respuesta = self.conversation.predict(input=mensaje)
            self.chat_result_ready.emit(respuesta)
        except Exception as e:
            self.error_ocurrido.emit(f"Error en API: {e}")

    @pyqtSlot(str)
    def run_limited_chat(self, mensaje):
        """
        Ejecuta el chat con memoria limitada a 8 interacciones.
        """
        if not self.limited_conversation:
            self.error_ocurrido.emit("Chat limitado no inicializado.")
            return

        # Verifica si ya alcanzamos el límite
        if self.interaction_count >= self.INTERACTION_LIMIT:
            self.chat_limit_reached.emit("Fin: Límite de 8 interacciones alcanzado.")
            return

        try:
            respuesta = self.limited_conversation.predict(input=mensaje)
            self.interaction_count += 1 # Incrementar el contador
            
            self.limited_chat_result_ready.emit(respuesta)

            if self.interaction_count == self.INTERACTION_LIMIT:
                self.chat_limit_reached.emit("Fin: Límite de 8 interacciones alcanzado.")
                
        except Exception as e:
            self.error_ocurrido.emit(f"Error en API: {e}")

class Load_ventana_modelos_basicos(QtWidgets.QDialog):

    trigger_simple_prompt = pyqtSignal(str)
    trigger_chat_memory = pyqtSignal(str)
    trigger_limited_chat = pyqtSignal(str)


    def __init__(self):
        super().__init__()
        uic.loadUi("interfaces/ventana_modelos_basicos.ui", self)  # type: ignore

        self.setWindowFlag(QtCore.Qt.FramelessWindowHint) # type: ignore
        self.setWindowOpacity(1)
        self.boton_cerrar.clicked.connect(self.cerrarVentana)  # type: ignore
        self.frame_superior.mouseMoveEvent = self.mover_ventana # type: ignore
        self.boton_menu.clicked.connect(self.mover_menu) # type: ignore

        #Botones para cambiar de página
        self.boton_prompt.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.page_prompt)) # type: ignore
        self.boton_memoria.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.page_memoria)) # type: ignore
        self.boton_chat.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.page_chat)) # type: ignore
        
        self.thread = QThread()
        self.worker = LlmWorker()
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.init_llm)
        self.worker.error_ocurrido.connect(self.mostrar_error)

        self.trigger_simple_prompt.connect(self.worker.run_simple_prompt)
        self.trigger_chat_memory.connect(self.worker.run_chat_memory)
        self.trigger_limited_chat.connect(self.worker.run_limited_chat)

        self.worker.simple_result_ready.connect(self.mostrar_respuesta_simple)
        self.worker.chat_result_ready.connect(self.mostrar_respuesta_chat)
        self.worker.limited_chat_result_ready.connect(self.mostrar_respuesta_limited_chat)
        self.worker.chat_limit_reached.connect(self.mostrar_limite_chat)

        self.thread.start()
        
        # --- PÁGINA DE PROMPT (page_prompt) ---
        self.boton_enviar.clicked.connect(self.ejecutar_prompt_simple) # type: ignore
        self.input_prompt.returnPressed.connect(self.ejecutar_prompt_simple) # type: ignore

        # --- PÁGINA DE MEMORIA (page_memoria) ---
        self.boton_enviar_2.clicked.connect(self.ejecutar_chat_con_memoria) # type: ignore
        self.input_prompt_2.returnPressed.connect(self.ejecutar_chat_con_memoria) # type: ignore
        
        # --- PÁGINA DE CHAT (page_chat)
        self.boton_enviar_3.clicked.connect(self.ejecutar_chat_limitado) # type: ignore
        self.input_prompt_3.returnPressed.connect(self.ejecutar_chat_limitado) # type: ignore

    def ejecutar_prompt_simple(self):
        prompt_texto = self.input_prompt.text() # type: ignore
        if not prompt_texto:
            return
        self.input_prompt.clear() # type: ignore
        self.output_response.setText("Procesando...") # type: ignore
        self.trigger_simple_prompt.emit(prompt_texto)

    @pyqtSlot(str)
    def mostrar_respuesta_simple(self, respuesta_texto):
        self.output_response.setText(respuesta_texto) # type: ignore

    def ejecutar_chat_con_memoria(self):
        mensaje = self.input_prompt_2.text() # type: ignore
        if not mensaje:
            return
        self.input_prompt_2.clear() # type: ignore
        self.output_response_2.append(f"<b>Tú:</b> {mensaje}") # type: ignore
        self.trigger_chat_memory.emit(mensaje)

    @pyqtSlot(str)
    def mostrar_respuesta_chat(self, respuesta_texto):
        self.output_response_2.append(f"<b>Gemini:</b> {respuesta_texto}") # type: ignore

    def ejecutar_chat_limitado(self):
        mensaje = self.input_prompt_3.text() # type: ignore
        if not mensaje:
            return
        self.input_prompt_3.clear() # type: ignore
        self.output_response_3.append(f"<b>Tú:</b> {mensaje}") # type: ignore
        # Emitir la señal para que el worker procese
        self.trigger_limited_chat.emit(mensaje)

    @pyqtSlot(str)
    def mostrar_respuesta_limited_chat(self, respuesta_texto):
        """ Muestra la respuesta del bot en el chat limitado """
        self.output_response_3.append(f"<b>Gemini:</b> {respuesta_texto}") # type: ignore

    @pyqtSlot(str)
    def mostrar_limite_chat(self, mensaje_limite):
        """ Se activa al llegar al límite de interacciones """
        self.output_response_3.append(f"<font color='blue'><b>{mensaje_limite}</b></font>") # type: ignore
        self.input_prompt_3.setEnabled(False) # type: ignore
        self.boton_enviar_3.setEnabled(False) # type: ignore

    @pyqtSlot(str)
    def mostrar_error(self, error_texto):
        """ Muestra un error en la(s) página(s) activa(s) """
        error_html = f"<font color='red'><b>Error:</b> {error_texto}</font>"
        self.output_response.append(error_html) # type: ignore
        self.output_response_2.append(error_html) # type: ignore
        self.output_response_3.append(error_html) # type: ignore


    # --- Métodos de la Ventana

    def mousePressEvent(self, event): # type: ignore
        self.clickPosition = event.globalPos() # type: ignore
    
    def mover_ventana(self, event): # type: ignore
        if self.isMaximized() == False:
            if event.buttons() == QtCore.Qt.LeftButton: # type: ignore
                self.move(self.pos() + event.globalPos() - self.clickPosition) # type: ignore
                self.clickPosition = event.globalPos() # type: ignore
                event.accept() # type: ignore
        if event.globalPos().y() <= 20: # type: ignore
            self.showMaximized()
        else:
            self.showNormal()

    def mover_menu(self):
        if True:			
            width = self.frame_lateral.width() # type: ignore
            normal = 0
            if width==0:
                extender = 200
                self.boton_menu.setText("Menú") # type: ignore
            else:
                extender = normal
                self.boton_menu.setText("") # type: ignore
                
            self.animacion = QPropertyAnimation(self.frame_lateral, b'minimumWidth') # type: ignore
            self.animacion.setDuration(300)
            self.animacion.setStartValue(width)
            self.animacion.setEndValue(extender)
            self.animacion.setEasingCurve(QtCore.QEasingCurve.InOutQuart) # type: ignore
            self.animacion.start()
            
    def cerrarVentana(self):
        if hasattr(self, 'thread'): 
            self.thread.quit()
            self.thread.wait() 
        self.close()