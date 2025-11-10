from langchain_google_genai import ChatGoogleGenerativeAI 
import os  # type: ignore
from dotenv import load_dotenv

# Cargar variable de entorno desde el archivo .env
load_dotenv()

#Inicializar el módelo
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7)

#Realizar una consulta
ans = llm.invoke("Escribe un poema sobre la inteligencia artificial en español.")
print(ans.text)