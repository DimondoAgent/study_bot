import time
from google.genai import Client
import os
from dotenv import load_dotenv

load_dotenv()

client = Client(api_key=os.getenv("GEMINI_API_KEY"))

def generate_summary(text: str) -> str:
    model = "gemini-2.5-flash"

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=model,
                contents=f"""
Ты — профессиональный ассистент для студентов.
Сделай структурированный конспект с заголовками и списками.

{text[:20000]}
"""
            )

            if response.text:
                return response.text

            return "⚠️ Empty response from model."

        except Exception as e:
            error_text = str(e)

            if "429" in error_text:
                print("⏳ Limit exceeded, retrying after a short wait...")
                time.sleep(20)
                continue

            return f"❌ Error with brain: {error_text}"

    return "❌ Limits exceeded. Please try again later."
1