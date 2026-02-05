from agno.models.groq import Groq
import os

def get_model(model_id="llama-3.3-70b-versatile"):
    return Groq(
        id=model_id,
        api_key=os.getenv("GROQ_API_KEY")
    )