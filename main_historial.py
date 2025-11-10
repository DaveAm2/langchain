#pip install langchain langchain-google-genai google-generativeai
#pip install python-dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferMemory
from dotenv import load_dotenv
import os


# Cargar variables del archivo .env
load_dotenv()

# Obtener la clave API desde las variables de entorno
api_key = os.getenv("GOOGLE_API_KEY")

# Verifica que esté cargada
if not api_key:
    raise ValueError("La variable GOOGLE_API_KEY no está definida en el archivo .env")

# Crear el modelo LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.7,
    google_api_key=api_key  # Puedes pasarla directamente
)

# Memoria para el historial de conversación
# La memoria se crea UNA VEZ aquí, fuera del bucle.
memory = ConversationBufferMemory()

# Cadena de conversación
# La cadena usa la instancia de memoria.
conversation = ConversationChain(
    llm=llm,
    memory=memory,
    verbose=True
)

# --- INICIO DE MODIFICACIÓN ---

# Define el número específico de interacciones
NUMERO_DE_INTERACCIONES = 8

print(f"Chat con Gemini (LangChain + .env). Tendrás {NUMERO_DE_INTERACCIONES} interacciones.\n")

# Bucle de conversación modificado para un número fijo de veces
# Usamos un bucle 'for' que itera 8 veces (de 0 a 7)
for i in range(NUMERO_DE_INTERACCIONES):
    
    # Agregamos un contador para que el usuario sepa cuántas interacciones van
    print(f"\n--- Interacción {i + 1} de {NUMERO_DE_INTERACCIONES} ---")
    
    mensaje = input("Tú: ")
    
    # Ya no es necesaria la condición "if mensaje.lower() in ['salir', 'exit']",
    # porque el bucle terminará solo después de 8 iteraciones.

    respuesta = conversation.predict(input=mensaje)
    print("Gemini:", respuesta)

print("\n--- Fin de la conversación: Se alcanzó el límite de 8 interacciones. ---")

# --- FIN DE MODIFICACIÓN ---