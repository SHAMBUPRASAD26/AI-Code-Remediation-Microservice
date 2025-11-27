from pydantic import BaseModel, Field
from typing import Dict


class LocalFixRequest(BaseModel):
    language: str = Field(..., example="java")
    cwe: str = Field(..., example="CWE-89")
    code: str = Field(..., example="public void doLogin(String user) { ... }")


class TokenUsage(BaseModel):
    input_tokens: int
    output_tokens: int


class LocalFixResponse(BaseModel):
    fixed_code: str
    diff: str
    explanation: str
    model_used: str
    token_usage: TokenUsage
    latency_ms: int
