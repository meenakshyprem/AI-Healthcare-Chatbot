from pydantic import BaseModel


class StartResponse(BaseModel):
    session_id: str
    message: str
    suggestions: list[str]


class MessageRequest(BaseModel):
    session_id: str
    message: str


class MessageResponse(BaseModel):
    reply: str
    suggestions: list[str]


class DocChatRequest(BaseModel):
    session_id: str
    question: str