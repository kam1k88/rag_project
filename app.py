
from fastapi import FastAPI
from pydantic import BaseModel
from generate import generate_answer

app = FastAPI()

class Question(BaseModel):
    query: str

@app.post("/ask")
async def ask_q(question: Question):
    answer = generate_answer(question.query)
    return {"query": question.query, "answer": answer}
