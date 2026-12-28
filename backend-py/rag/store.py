import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector

load_dotenv()

embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")
store = PGVector(
    embeddings=embeddings,
    collection_name="pdf_chunks",
    connection=os.getenv("DATABASE_URL"),
    use_jsonb=True,
)


