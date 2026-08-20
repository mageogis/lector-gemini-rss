from google import genai

client = genai.Client()

print("\n--- MODELOS DISPONIBLES EN TU API KEY ---")
for model in client.models.list():
    print(model.name)
