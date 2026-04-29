# 🧠 WikiQuiz — AI-Powered Wikipedia Quiz Generator

Generate quizzes from any Wikipedia article using Groq AI (Llama 3.1) via LangChain.

---

## 🗂 Project Structure

```
wiki-quiz/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes.py        # FastAPI endpoints
│   │   │   └── schemas.py       # Pydantic request/response models
│   │   ├── core/
│   │   │   ├── config.py        # Settings via pydantic-settings
│   │   │   └── database.py      # SQLAlchemy engine + session
│   │   ├── models/
│   │   │   └── models.py        # ORM models: Article, QuizQuestion
│   │   ├── prompts/
│   │   │   └── templates.py     # LangChain prompt templates
│   │   ├── services/
│   │   │   ├── scraper.py       # BeautifulSoup Wikipedia scraper
│   │   │   ├── llm_service.py   # Groq LLM calls via LangChain
│   │   │   └── quiz_service.py  # Orchestration + DB persistence
│   │   └── main.py              # FastAPI app + CORS + startup
│   ├── alembic/                 # DB migrations
│   ├── alembic.ini
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── public/index.html
│   └── src/
│       ├── components/
│       │   ├── QuizDisplay.jsx  # Renders questions (Study + Quiz mode)
│       │   └── DetailsModal.jsx # Modal for history details
│       ├── pages/
│       │   ├── GenerateQuizPage.jsx  # Tab 1
│       │   └── HistoryPage.jsx       # Tab 2
│       ├── services/api.js      # Axios API calls
│       ├── App.jsx
│       ├── index.js
│       └── index.css
└── sample_data/
    ├── example_urls.txt
    └── alan_turing_output.json
```

---

## ⚙️ Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL (running locally)
- Groq API key (free at [console.groq.com](https://console.groq.com))

---

## 🚀 Setup Instructions

### 1. Clone & navigate
```bash
git clone <your-repo-url>
cd wiki-quiz
```

---

### 2. PostgreSQL — Create the database
```bash
psql -U postgres
CREATE DATABASE wiki_quiz;
\q
```

> **Note:** If PostgreSQL is running on a non-default port, update `DATABASE_URL` in `.env` accordingly (e.g., port `5433` or `1404`).

---

### 3. Backend setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create your .env file
cp .env.example .env
```

**Edit `backend/.env`:**
```env
GROQ_API_KEY=your_actual_groq_api_key
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/wiki_quiz
CORS_ORIGINS=http://localhost:3000
```

> Get a free Groq API key at [console.groq.com](https://console.groq.com) → API Keys → Create API key

**Start the backend:**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend runs at: http://localhost:8000  
Swagger docs at: http://localhost:8000/docs

---

### 4. Frontend setup

```bash
cd frontend
npm install
npm start
```

Frontend runs at: http://localhost:3000

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/api/quiz/generate` | Generate quiz from Wikipedia URL |
| `GET` | `/api/quiz/history` | List all past quizzes |
| `GET` | `/api/quiz/{id}` | Get single quiz by ID |
| `GET` | `/api/quiz/preview?url=...` | Preview article title before generating |

### POST /api/quiz/generate — Request body:
```json
{
  "url": "https://en.wikipedia.org/wiki/Alan_Turing",
  "force_regenerate": false
}
```

---

## 🧪 Testing the API

```bash
# Health check
curl http://localhost:8000/

# Generate quiz
curl -X POST http://localhost:8000/api/quiz/generate \
  -H "Content-Type: application/json" \
  -d '{"url": "https://en.wikipedia.org/wiki/Alan_Turing"}'

# Get history
curl http://localhost:8000/api/quiz/history

# Get specific quiz
curl http://localhost:8000/api/quiz/1
```

---

## 🧠 LangChain Prompt Templates

All prompts are in `backend/app/prompts/templates.py`:

- **QUIZ_GENERATION_PROMPT** — Generates 5–10 questions with options, answer, explanation, difficulty
- **RELATED_TOPICS_PROMPT** — Suggests related Wikipedia articles for further reading
- **KEY_ENTITIES_PROMPT** — Extracts people, organizations, and locations via NER

---

## ✨ Features

### Core
- ✅ Wikipedia HTML scraping (BeautifulSoup, no API)
- ✅ AI quiz generation using Groq (Llama 3.1) via LangChain
- ✅ 7 questions by default, adjustable
- ✅ Four options per question with correct answer + explanation
- ✅ Three difficulty levels: easy / medium / hard
- ✅ Key entity extraction (people, orgs, locations)
- ✅ Related Wikipedia topics
- ✅ PostgreSQL storage
- ✅ Tab 1: Generate Quiz
- ✅ Tab 2: Quiz History with Details modal

### Bonus
- ✅ Take Quiz mode (answers hidden until selected)
- ✅ URL preview before processing (auto-fetches article title)
- ✅ Raw HTML stored in DB for reference
- ✅ Caching — duplicate URLs return stored result instantly
- ✅ Re-generate option to force fresh scrape + LLM run

---

## 🛡 Error Handling

- Invalid URLs → 422 with descriptive message
- Wikipedia HTTP errors / timeouts → 503 with user-friendly message
- LLM JSON parsing failures → retried, fallback to empty list
- Entity/topic extraction failures are non-fatal (quiz still returns)
- Frontend shows toast notifications for all errors

---

## 📸 Screenshots

See `sample_data/` folder for example JSON outputs.
Screenshots should be added after running the app locally.