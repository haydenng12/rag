import os
import httpx


class Claude:
    def __init__(self, model, limit):
        self.model, self.limit = model, limit

    def generate(self, system, prompt):
        response = httpx.post(
            "https://api.anthropic.com/v1/messages", timeout=90,
            headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"},
            json={"model": self.model, "max_tokens": self.limit, "system": system,
                  "messages": [{"role": "user", "content": prompt}]})
        response.raise_for_status()
        return response.json()["content"][0]["text"]
