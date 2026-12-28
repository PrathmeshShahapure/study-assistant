from dotenv import load_dotenv
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")
store = InMemoryVectorStore(embeddings)

store.add_texts([
    "Photosynthesis produces glucose using sunlight.",
    "The French Revolution began in 1789.",
    "Mitochondria release energy from food.",
])

