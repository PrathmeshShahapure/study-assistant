import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from fastapi.responses import JSONResponse
from langchain_groq import ChatGroq
from rag.prompt import ask_prompt
from rag.store import store
from schemas import GenerateRequest, Flashcards, Quiz,AskRequest
from uuid import uuid4
from fastapi import UploadFile, HTTPException
from rag.loader import load_pdf
from rag.chunk import chunk_documents


load_dotenv()  

app = FastAPI()

origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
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

MAX_SIZE = 2 * 1024 * 1024  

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
    docs = store.similarity_search(body.question,k=2,filter={"document_id": body.document_id})
    context = "\n\n".join(doc.page_content for doc in docs)
    chain = ask_prompt | llm
    response = chain.invoke({"context": context, "question": body.question})
    return {
    "answer": response.content,
    "sources": [
        {"page": doc.metadata["page"], "text": doc.page_content}
        for doc in docs
    ],
}

@app.post("/api/upload")
def upload(file: UploadFile):
    if file.size > MAX_SIZE:
        raise HTTPException(413, "PDF must be 2 MB or smaller.")

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are allowed.")
    try:
        pages = load_pdf(file.file)
    except Exception:
        raise HTTPException(400, "Could not read this PDF.")

    chunks = chunk_documents(pages)
    if not chunks:
        raise HTTPException(400, "No text found. Scanned PDFs aren't supported yet.")

    document_id = str(uuid4())                 
    for chunk in chunks:
        chunk.metadata["document_id"] = document_id

    try:
        store.add_documents(chunks)
    except Exception as error:
        print("Embedding error:", error)
        raise HTTPException(502, "Could not process the PDF. Please try again shortly.")            

    return {"document_id": document_id, "chunks": len(chunks)}