from typing import Literal
from pydantic import BaseModel, Field

class GenerateRequest(BaseModel):
    title_or_content: str = Field(min_length=1, max_length=1000)
    type: Literal["flashcards", "quiz"]

class Flashcard(BaseModel):
    id: int
    question: str
    answer: str

class Flashcards(BaseModel):
    flashcards: list[Flashcard]

class Question(BaseModel):
    id: int
    question: str
    options: list[str]
    correctAnswer: str

class Quiz(BaseModel):
    quiz: list[Question]

class AskRequest(BaseModel):
    question: str
    document_id:str