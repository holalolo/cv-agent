import os

from dotenv import load_dotenv
from google import genai

load_dotenv()  # reads the .env file
MODEL = os.environ["GEMINI_MODEL"]

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
answer = client.models.generate_content(
    model=MODEL,
    contents="Reply with exactly these two words: connection works",
)
print("Model:", MODEL)
print("Answer:", answer.text)
print("Tokens used:", answer.usage_metadata.total_token_count)