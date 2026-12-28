# AI Study Assistant

Turn a topic or your notes into flashcards and quizzes, or attach a PDF and ask questions about it.

**Live app:** https://study-assistant-lyart-rho.vercel.app

## Features

- **Flashcards** generated from a topic or study notes (up to 1000 characters)
- **Quizzes** with multiple-choice questions, a score, and a retest of wrong answers
- **Ask your PDF**: attach a text-based PDF (up to 4 MB) and ask questions about it
- **Page references**: see which pages were searched for each answer

Flashcards and quizzes use typed text only. An attached PDF is used only for questions.

## Tech stack

| Part | Tools |
|---|---|
| Frontend | React, Vite, Tailwind CSS, React Router, Axios |
| Backend | FastAPI, Pydantic |
| AI | LangChain, Groq (`openai/gpt-oss-20b`), Gemini embeddings (`gemini-embedding-001`) |
| PDF reading | pypdf |
| Database | Neon Postgres with pgvector |
| Hosting | Vercel (frontend and backend) |

## How PDF question answering works (RAG)

```text
Upload:  PDF -> read text -> split into chunks -> create embeddings -> save in Postgres
Ask:     question -> find the 4 closest chunks of that PDF -> LLM answers from them
```

If the answer is not in those chunks, the model is told to say it doesn't know.

## Run it locally

You need Node.js, Python 3.13, a Groq API key, a Gemini API key and a Postgres database with pgvector (for example, Neon).

```bash
git clone https://github.com/PrathmeshShahapure/study-assistant.git
cd study-assistant
```

### Backend

```bash
cd backend-py
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create `backend-py/.env`:

```env
GROQ_API_KEY=your_groq_key
GOOGLE_API_KEY=your_gemini_key
DATABASE_URL=postgresql+psycopg://user:password@host/dbname?sslmode=require
# Optional, defaults to http://localhost:5173
ALLOWED_ORIGINS=http://localhost:5173
```

The connection string must start with `postgresql+psycopg://`. The tables are created automatically.

```bash
fastapi dev main.py --port 3000
```

API docs: http://localhost:3000/docs

### Frontend

In a second terminal:

```bash
cd frontend
npm install
```

Create `frontend/.env`:

```env
VITE_API_URL=http://localhost:3000
```

```bash
npm run dev
```

Open http://localhost:5173

## API

| Method and path | Send | Returns |
|---|---|---|
| `GET /health` | nothing | status message |
| `POST /api/generate` | `title_or_content`, `type` (`flashcards` or `quiz`) | flashcards or quiz |
| `POST /api/upload` | PDF as form field `file` | `document_id`, `chunks` |
| `POST /api/ask` | `document_id`, `question` | `answer`, `sources` |

## Deployment

- **Backend:** run `npx vercel --prod` inside `backend-py`, with the variables above set in the Vercel project. Set `ALLOWED_ORIGINS` to the frontend URL without a trailing slash.
- **Frontend:** set `VITE_API_URL` to the backend URL.

## Current limitations

- Scanned (image-only) PDFs are not supported.
- There is no login or rate limiting.
- Uploaded PDF text stays in the database until deleted manually.
- Refreshing the page means attaching the PDF again.
- Each question is answered on its own, with no chat history.

## Author

Prathmesh Shahapure