# create this file in models file
from pydantic import BaseModel

class ChatRequest(BaseModel):
    message: str
