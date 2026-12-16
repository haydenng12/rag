from src.core.providers.claude_client import Claude
from src.core.providers.gpt_client import GPT
from src.core.providers.local_llm import Ollama


def create(config):
    name = config["provider"]
    if name == "extractive":
        return None
    args = config["models"][name], config["max_tokens"]
    if name == "local":
        return Ollama(*args, config["ollama_url"])
    return {"gpt": GPT, "claude": Claude}[name](*args)
