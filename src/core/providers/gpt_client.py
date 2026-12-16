import os
import httpx


class GPT:
    def __init__(self, model, limit):
        self.model, self.limit = model, limit

    def generate(self, system, prompt):
        response = httpx.post(
            "https://api.openai.com/v1/chat/completions", timeout=90,
            headers={"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]},
            json={"model": self.model, "max_completion_tokens": self.limit,
                  "messages": [{"role": "system", "content": system},
                               {"role": "user", "content": prompt}]})
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
