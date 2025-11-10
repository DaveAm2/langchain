# Añade estas importaciones al inicio de tu archivo
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
# (Asegúrate de tener instaladas las librerías: pip install langchain-google-genai langchain)
from dotenv import load_dotenv
import os
import logging

# Silenciar logs
os.environ["GRPC_VERBOSITY"] = "NONE"
os.environ["GRPC_CPP_VERBOSITY"] = "NONE"
logging.getLogger("absl").setLevel(logging.ERROR)
logging.getLogger("grpc").setLevel(logging.ERROR)

# Cargar API Key
load_dotenv()

# Modelo
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7)

# Prompts
prompt_resumen = PromptTemplate.from_template("Resume el siguiente texto: {input}")
prompt_traduccion = PromptTemplate.from_template("Tradúcelo al inglés: {input}")

# Encadenar los pasos usando el nuevo estilo RunnableSequence
chain_resumen = prompt_resumen | llm # type: ignore
chain_traduccion = prompt_traduccion | llm # type: ignore

# Crear la cadena secuencial simple
chain_final = chain_resumen | chain_traduccion # type: ignore

# Ejecutar (se pasa texto directamente, no diccionario)
resultado = chain_final.invoke("La inteligencia artificial está transformando la educación...") # type: ignore

# Extraer texto limpio
texto_final = resultado.content if hasattr(resultado, "content") else str(resultado) # type: ignore

print(texto_final.strip()) # type: ignore