from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

class AnalyzeRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    text: str
    source_type: Literal['TEXT','IMAGE_TEXT','EMAIL','DOCUMENT'] = 'TEXT'
    language: str = Field(default='pt-BR', max_length=32)
    metadata: dict[str, Any] = Field(default_factory=dict, max_length=32)

class AnalyzeResponse(BaseModel):
    decision: Literal['ALLOW','REVIEW','BLOCK']
    risk_score: float
    trace_id: str
    source_type: str
    model_version: str
