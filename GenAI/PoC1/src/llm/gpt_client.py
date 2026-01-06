import os, yaml, openai
from src.llm.base import BaseLLMClient

class GPTClient(BaseLLMClient):
    def __init__(self, config_path="config/model_config.yaml"):
        with open(config_path, "r") as f:
            cfg = yaml.safe_load(f)["model"]
        api_key = os.getenv("OPENAI_API_KEY", cfg.get("api_key", ""))
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set.")
        openai.api_key = api_key
        self.model_name = cfg["model_name"]
        self.temperature = cfg.get("temperature", 0.2)
        self.max_tokens = cfg.get("max_tokens", 500)

    def generate(self, prompt: str) -> str:
        resp = openai.ChatCompletion.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens
        )
        return resp["choices"][0]["message"]["content"]
