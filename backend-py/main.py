from dotenv import load_dotenv
from fastapi.responses import JSONResponse
from langchain_groq import ChatGroq
from rag.prompt import ask_prompt
from rag.store import store
from schemas import GenerateRequest, Flashcards, Quiz,AskRequest

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()  

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

llm = ChatGroq(model="openai/gpt-oss-20b")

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
        structured_llm = llm.with_structured_output(SCHEMAS[body.type], method="json_schema")
        result = structured_llm.invoke(
            f"{PROMPTS[body.type]}\n\nStudy material:\n{body.title_or_content}"
        )
        return {"title": body.title_or_content, **result.model_dump()}
    except Exception as error:
        print("Generate error:", error)
        return JSONResponse(status_code=500, content={"message": "Failed to generate study material. Please try again."})

@app.post("/api/ask")
def ask(body: AskRequest):
    docs = store.similarity_search(body.question, k=2)
    context = "\n\n".join(doc.page_content for doc in docs)
    chain = ask_prompt | llm
    response = chain.invoke({"context": context, "question": body.question})
    return {"answer": response.content, "sources": [doc.page_content for doc in docs]}