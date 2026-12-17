
import os
from dotenv import load_dotenv
from google import genai

# Charger les variables du fichier .env
load_dotenv()

# Vérifier la présence de la clé
if not os.getenv("GEMINI_API_KEY"):
    raise ValueError("GEMINI_API_KEY introuvable dans .env")

# Initialiser Gemini
client = genai.Client()

# Envoyer une première requête
response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Explain in two sentences what customer feedback analysis is."
)

print(response.text)
