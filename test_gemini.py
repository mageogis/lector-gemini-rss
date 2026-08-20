import os
from google import genai

# Inicializa el cliente usando automáticamente la variable GEMINI_API_KEY
client = genai.Client()

response = client.models.generate_content(
    model="gemini-flash-latest",
    contents="Di simplemente: 'Entorno configurado correctamente con la API de Gemini.'",
)

print("\n--- Respuesta del Modelo ---")
print(response.text)
