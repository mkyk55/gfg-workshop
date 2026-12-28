# Legal Case Assistant

**Source-referenced answers from legal documents using React, FastAPI, LangChain, and OpenAI.**

Legal Case Assistant is a hackathon prototype that helps advocates search their own case documents. A user can create an account, upload a searchable PDF, and ask a question in plain language. The app retrieves relevant passages and generates an answer with the document name, PDF page, and excerpt for review.

> **Prototype:** Answers can be incomplete or incorrect. An advocate should check the original document. Do not use this app as a substitute for legal judgment.

## The problem

Legal professionals often need to find particular facts, decisions, or passages within lengthy judgments and case files. Manual review can be time-consuming, while a generated answer without a visible source can be difficult to verify.

## The solution

The application uses **retrieval-augmented generation (RAG)** to search uploaded document text before generating an answer. Its goal is to make relevant passages easier to find and inspect, while keeping the human reviewer responsible for the final interpretation.

### Example

1. Upload a judgment as a text-based PDF.
2. Ask: **“Which charges did the court quash?”**
3. Review the generated answer, the PDF page number, and the supporting passage.
4. Check the answer against the original judgment.

If the selected passages do not provide enough evidence, the model is instructed to say so. This behavior is not guaranteed and should be tested.

## Features

- Account registration and sign-in with hashed passwords and expiring JWTs.
- Upload searchable PDFs and list documents associated with the signed-in account.
- Split extracted PDF text into page-referenced chunks with LangChain.
- Search document chunks using OpenAI embeddings and cosine similarity.
- Generate answers with GPT-4o-mini using retrieved passages.
- Display the source filename, PDF page position, and excerpt.
- Store users, document text, and embeddings in SQLite.

## How it works

```text
React frontend
  |-- Sign up / sign in ------> FastAPI ------> SQLite users
  |-- Upload PDF -------------> FastAPI ------> text chunks in SQLite
  |-- Ask a question ---------> FastAPI
                                  |-- OpenAI embeddings
                                  |-- cosine similarity search
                                  |-- GPT-4o-mini answer
                                  `-- answer + source excerpts --> React
```

1. **Authenticate:** The user signs up and signs in. The backend returns a signed access token.
2. **Extract:** On upload, the backend extracts selectable text and splits it into chunks while retaining PDF page positions.
3. **Embed:** On the first question after an upload, unindexed chunks are sent to OpenAI for embeddings. The vectors are stored in SQLite for reuse.
4. **Retrieve:** The question is embedded and compared with the user's document vectors. Up to four matching chunks are selected.
5. **Answer:** The selected passages and question are sent to GPT-4o-mini. The API returns an answer and the referenced source passages.

## Technology

| Layer | Technology |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI, Pydantic, SQLAlchemy |
| Database | SQLite |
| PDF processing | pypdf and LangChain text splitters |
| Embeddings | OpenAI `text-embedding-3-small` through LangChain |
| Answer model | OpenAI `gpt-4o-mini` through LangChain |
| Authentication | Argon2 password hashing and signed JWTs |

## Project structure

```text
case-file-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py              # API routes
│   │   ├── config.py            # Environment settings
│   │   ├── database.py          # Database connections
│   │   ├── models.py            # SQLite tables
│   │   ├── schemas.py           # API data validation
│   │   ├── security.py          # Password hashing and JWTs
│   │   └── services/
│   │       ├── documents.py     # PDF extraction and splitting
│   │       ├── answer.py        # Retrieval and answer generation
│   │       └── vectors.py       # Cosine similarity
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── App.jsx              # Authentication and workspace UI
    │   ├── main.jsx             # React entry point
    │   ├── styles.css
    │   └── services/api.js      # Backend requests
    ├── .env.example
    └── package.json
```

## Run locally

### Prerequisites

- Python 3.10 or later; Python 3.12 is a suitable choice.
- A Node.js version supported by Vite 7, such as Node.js 20.19+ in the 20.x series or 22.12+ in the 22.x series.
- An OpenAI API key with access to the configured models and suitable API billing or credits.
- A text-based PDF that you are permitted to use.

The examples below use **PowerShell on Windows**. Run the backend and frontend in separate terminals. Start from the project root for each section.

### 1. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If `backend/.env` does not already exist, create it from the example:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

Set the following values in `backend/.env`:

```env
JWT_SECRET=replace_with_your_private_random_secret
LLM_API_KEY=replace_with_your_openai_api_key
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
```

`JWT_SECRET` must contain at least 32 characters. Generate a random secret locally:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Keep the generated value and API key private. `OPENAI_API_KEY` is also supported; it takes precedence if both key variables are set. The model names are configurable. Keep the same JWT secret between restarts unless you intend to invalidate existing tokens.

Start the API from the backend directory:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`, with interactive documentation at `http://127.0.0.1:8000/docs`. SQLite creates `backend/case_assistant.db` when the backend first starts.

### 2. Frontend

In a separate terminal, from the project root:

```powershell
cd frontend
npm install
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
npm run dev
```

Open the address printed by Vite, usually `http://localhost:5173`. The default frontend API address is `http://127.0.0.1:8000`; change `VITE_API_URL` in `frontend/.env` if your backend runs elsewhere.

## Demo guide

1. Create an account and sign in.
2. Upload a searchable PDF. For a public demo, use fictional material or a document you have permission to share.
3. Ask a question that the document answers, such as: **“What did the court decide?”**
4. Show the answer and source card, then check the cited page in the original PDF.
5. Ask a question whose answer is absent from the PDF and assess whether the app correctly reports insufficient information.

The app searches **all documents owned by the account**; it does not yet offer a case or document selector. For a focused demo, use a new account or upload only the intended demo document.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/signup` | Create an account |
| POST | `/api/auth/signin` | Sign in and receive an access token |
| GET | `/api/documents` | List the signed-in user's documents |
| POST | `/api/documents` | Upload a PDF |
| POST | `/api/questions` | Search documents and generate an answer |

Document and question endpoints require `Authorization: Bearer <token>`. Visit `/docs` for request and response schemas.

## Tests

The repository includes unit tests for cosine similarity. Run them from the backend directory:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

These tests do **not** verify the full frontend, authentication flow, OpenAI connection, or answer accuracy. For evaluation, prepare a set of questions with expected answers and pages, including questions that the documents cannot answer. Record retrieval and citation accuracy instead of assuming the model is always correct.

## Limitations, privacy, and security

- This is a **development prototype**, not a production-ready legal system. Answers and source references can be wrong or incomplete.
- PDFs must contain selectable text; OCR for scanned pages is not included. Uploads are limited to 10 MB and 200 pages.
- Page references are PDF page positions and may differ from page numbers printed in a document.
- The original PDF is not stored by the app. SQLite stores filenames, extracted text chunks, and embeddings locally without application-level encryption.
- Uploaded document text is sent to OpenAI to generate embeddings. Each question and selected passages are sent to OpenAI for answer generation. Requests can incur API charges. Review confidentiality obligations and provider terms before using real client information.
- Search covers all documents for a signed-in user and selects up to four chunks; it may miss relevant passages. Embeddings are scanned in memory, so this approach is intended for small collections.
- Browser tokens are kept in memory. Refreshing the page signs the user out; sign-out does not revoke an already issued token before expiry.
- Before production use, add HTTPS, rate limiting, token revocation, audit logging, backup and retention policies, malware scanning, stronger error handling, and appropriate security, privacy, and legal review.

## Troubleshooting

- **`jwt_secret Field required`:** Confirm that the file is named `backend/.env`, not `.env.example` or `.env.txt`, and start Uvicorn from the backend directory.
- **`401 Invalid or expired credentials`:** Check the sign-in details or sign in again if the access token expired.
- **No text found in the PDF:** Try a PDF with selectable text. Scanned images require OCR.
- **`503` on a question:** Check that an OpenAI API key is configured in `backend/.env`.
- **`502` on a question:** The starter reports search, database, and model/provider failures with a generic error. Check the backend logs, model access, API billing, key, and network connection.

## Future improvements

- Case folders and document selection.
- PDF preview with page navigation and source highlighting.
- OCR for scanned documents.
- Document deletion and retention controls.
- Retrieval evaluation, more specific errors, and end-to-end tests.
- Production security and deployment controls.
