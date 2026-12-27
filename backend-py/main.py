from dotenv import load_dotenv
from fastapi.responses import JSONResponse
from groq import Groq
from schemas import GenerateRequest, Flashcards, Quiz

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()
groq = Groq()  

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"message": "hi i am alive"}

PROMPTS = {
    "flashcards": 'Generate 5 flashcards. Return only JSON: '
        '{"flashcards": [{"id": 1, "question": "...", "answer": "..."}]}',
    "quiz": 'Generate 5 multiple-choice questions, each with 4 options and one correct answer. '
        'correctAnswer must exactly match an option. Return only JSON: '
        '{"quiz": [{"id": 1, "question": "...", "options": ["..."], "correctAnswer": "..."}]}',
}
SCHEMAS = {"flashcards": Flashcards, "quiz": Quiz}

@app.post("/api/generate")
def generate(body: GenerateRequest):
    try:
        response = groq.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[{
                "role": "user",
                "content": f"{PROMPTS[body.type]}\n\nStudy material:\n{body.title_or_content}",
            }],
            response_format={"type": "json_object"},
        )
        result = SCHEMAS[body.type].model_validate_json(response.choices[0].message.content)
        return {"title": body.title_or_content, **result.model_dump()}
    except Exception as error:
        print("Generate error:", error)
        return JSONResponse(status_code=500, content={"message": "Failed to generate study material. Please try again."})