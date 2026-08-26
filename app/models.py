from pydantic import BaseModel
from typing import Optional

class GenerateRequest(BaseModel):
    prompt: str
    max_tokens: Optional[int] = 100
    temperature: Optional[float] = 0.7

class GenerateResponse(BaseModel):
    response: str
    cached: bool
    time_ms: float
    tokens_used: int
    model: str = "tinyllama"
