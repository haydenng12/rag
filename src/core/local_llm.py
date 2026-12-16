import httpx


class Ollama:
    def __init__(self, model, limit, url):
        self.model, self.limit, self.url = model, limit, url

    def generate(self, system, prompt):
        response = httpx.post(self.url + "/api/generate", timeout=180,
                              json={"model": self.model, "system": system, "prompt": prompt,
                                    "stream": False, "format": "json",
                                    "options": {"num_predict": self.limit, "temperature": 0}})
        response.raise_for_status()
        return response.json()["response"]
