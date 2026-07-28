from fastapi import FastAPI
from pydantic import BaseModel

from src.rag import ask

app = FastAPI()


class ChatRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {"message": "Mediguide API is running"}


@app.post("/chat")
def chat(request: ChatRequest):
    answer = ask(request.question)

    return {
        "question": request.question,
        "answer": answer
    }