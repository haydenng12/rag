from .claude_client import Claude
from .gpt_client import GPT
from .local_llm import Ollama


def create(config):
    name = config["provider"]
    if name == "extractive":
        return None
    args = config["models"][name], config["max_tokens"]
    if name == "local":
        return Ollama(*args, config["ollama_url"])
    return {"gpt": GPT, "claude": Claude}[name](*args)
