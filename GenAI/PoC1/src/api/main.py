import os
from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel, Field
from src.services.faq_service import answer_question
from src.utils.logger import setup_logging, logger
from src.utils.rate_limiter import SlidingWindowRateLimiter

setup_logging()
app = FastAPI(title="FAQ Bot API", version="0.1.0")

limiter = SlidingWindowRateLimiter(limit=60, window_sec=60)

class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=2000)

class AskResponse(BaseModel):
    answer: str
    from_cache: bool = False

API_KEY = os.getenv("APP_API_KEY")

def client_key(req: Request) -> str:
    return req.client.host if req.client else "unknown"

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ask", response_model=AskResponse)
async def ask(req: Request, body: AskRequest):
    if API_KEY:
        hdr = req.headers.get("x-api-key")
        if hdr != API_KEY:
            raise HTTPException(status_code=401, detail="Invalid API key")
    allowed, remaining = limiter.allow(client_key(req))
    if not allowed:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    logger.info("Question received", extra={"question_len": len(body.question)})
    try:
        result = answer_question(body.question)
        
        return AskResponse(**result)
    except Exception as e:
        logger.exception("Failed to answer question")
        raise HTTPException(status_code=500, detail=str(e))
