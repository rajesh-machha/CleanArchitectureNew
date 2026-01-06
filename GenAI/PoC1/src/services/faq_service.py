from src.prompt_engineering.templates import load_prompt
from src.utils import cache
from src.llm.gpt_client import GPTClient

def answer_question(question: str) -> dict:
    system, user = load_prompt("faq_bot", question=question)
    prompt = f"{system}\n\n{user}"
    cached = cache.check_cache(prompt)
    if cached:
        return {"answer": cached, "from_cache": True}
    client = GPTClient()
    answer = client.generate(prompt)
    cache.save_cache(prompt, answer)
    return {"answer": answer, "from_cache": False}
