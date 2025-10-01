import uuid
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, description="The user's natural language query.")
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique session identifier.")

class ChatResponse(BaseModel):
    answer: str
    session_id: str