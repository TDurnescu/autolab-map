from pydantic import BaseModel, HttpUrl
from typing import Literal, List, Optional

EntityType = Literal["Academic","Industry","Gov","Nonprofit"]

class ExtractResult(BaseModel):
    capabilities: List[str] = []
    stated_goals: Optional[str] = None
    compounds: List[str] = []
    earliest_evidence_year: Optional[int] = None
    snippets: list[dict] = []  # {field, quote, url, confidence}