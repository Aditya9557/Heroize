import os
import json
import requests
from app.core.config import settings

class GroqGenerator:
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.endpoint = "https://api.groq.com/openai/v1/chat/completions"
        self.model = "mixtral-8x7b-32768"  # example model; can be changed via env if needed

    def generate(self, query: str, tradition: str, themes: list, retrieved: list, tone: str = "calm") -> str:
        if not self.api_key:
            raise RuntimeError("Groq API key not configured")
        # Build a concise system prompt that forces the model to stay factual
        system_prompt = (
            "You are a philosophical guidance assistant. Use ONLY the provided retrieved knowledge records. "
            "Do NOT fabricate quotations or attribute statements to thinkers that are not in the records. "
            "Generate a calm, practical explanation for the user's query, incorporate the selected tradition and themes, "
            f"and adopt a {tone} tone. Include up to three practical reflection steps drawn from the practice_steps fields of the records."
        )
        # Prepare messages
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Query: {query}"},
        ]
        # Append retrieved knowledge as a JSON block for reference
        knowledge_blob = json.dumps(retrieved, ensure_ascii=False, indent=2)
        messages.append({"role": "assistant", "content": f"Retrieved knowledge:\n{knowledge_blob}"})
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 1024,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        response = requests.post(self.endpoint, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        # Extract the assistant message
        answer = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        return answer.strip()
