# StudyMate AI — Document RAG Assistant

A small AI product for asking questions about uploaded study notes and documents. The Streamlit frontend talks to a FastAPI backend. The backend retrieves relevant document chunks and sends that context to Groq for a grounded answer.

## Features
- Upload PDF, TXT and Markdown files
- Ask questions about uploaded documents
- Show the source document and chunk used for each answer
- FastAPI endpoints: `/`, `/health`, `/documents` (GET/POST), `/upload`, `/ask`, and `/documents/{title}` (DELETE)
- Groq API key is read from an environment variable

## 1. Requirements
Install Python 3.10 or newer. Install VS Code if you want to edit the project.

## 2. Run locally (Windows)
Open a terminal in the main `StudyMate_AI_RAG_Project` folder:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create the backend environment file:

```bash
copy backend\.env.example backend\.env
```

Open `backend/.env` and replace the placeholder with your Groq key. Do not add quotes:

```env
GROQ_API_KEY=your_real_groq_key
GROQ_MODEL=llama-3.3-70b-versatile
```

Start the backend in Terminal 1 (from the project root):

```bash
uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000/health` and check `api_key_set` is `true`. Open `http://127.0.0.1:8000/docs` to test endpoints.

Start the Streamlit frontend in Terminal 2 (also from project root):

```bash
streamlit run frontend/app.py
```

The app opens in your browser. The sidebar backend URL should be `http://127.0.0.1:8000`.

## 3. Groq API key
Create a key at https://console.groq.com/keys. Store it only in `backend/.env` locally or in Railway Variables after deployment. Never paste it into `frontend/app.py`, GitHub, screenshots, or chat messages.

The default model is `llama-3.3-70b-versatile`. If Groq no longer offers it to your account, check the current model list at https://console.groq.com/docs/models and update `GROQ_MODEL`.

## 4. Deploy backend on Railway
1. Push this project to a GitHub repository. Ensure `backend/.env` is NOT committed (the `.gitignore` excludes it).
2. In Railway, create a project from the GitHub repository.
3. Set the service Root Directory to `backend`.
4. Set the Start Command to:
   `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. In Railway Variables, add:
   - `GROQ_API_KEY` = your Groq key
   - `GROQ_MODEL` = `llama-3.3-70b-versatile`
6. Generate a public domain in Railway Networking.
7. Test `https://YOUR-RAILWAY-DOMAIN/health` and `/docs`.

## 5. Deploy frontend on Streamlit Community Cloud
1. Push the project to GitHub.
2. Open https://share.streamlit.io/ and connect your GitHub repository.
3. Set the app file path to `frontend/app.py`.
4. In Advanced settings / Secrets, add:

```toml
API_URL = "https://YOUR-RAILWAY-DOMAIN"
```

5. Deploy. The app will use the Railway backend URL from Streamlit Secrets.

## 6. API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend status and API-key status |
| GET | `/documents` | List uploaded documents |
| POST | `/documents` | Add text using JSON/Pydantic |
| POST | `/upload` | Upload PDF/TXT/MD |
| POST | `/ask` | Retrieve context and generate answer with Groq |
| DELETE | `/documents/{title}` | Delete a document |

Example request for `/ask`:

```json
{
  "question": "What is RAG?",
  "top_k": 3
}
```

## 7. Important notes
- This starter uses lightweight keyword-based retrieval to keep setup simple. It is a small RAG demonstration, not a semantic embedding search engine.
- Documents are held in backend memory. On a restart or redeploy, upload them again. The included sample notes load automatically at startup.
- A scanned/image-only PDF may not contain extractable text. Use a text-based PDF or TXT file.
- Do not upload private, confidential, or sensitive documents.
- Free hosting/API quotas and provider changes can affect availability. No project can be guaranteed error-free on every computer or account, but the included setup is designed to avoid common configuration mistakes.

## Troubleshooting
- `api_key_set: false`: check that `backend/.env` exists and the variable is named exactly `GROQ_API_KEY`; restart the backend.
- `ModuleNotFoundError`: activate the virtual environment and run `pip install -r requirements.txt`.
- `502 Groq request failed`: verify the key, model ID, internet connection and Groq quota.
- Frontend cannot connect: make sure the backend is running and the API URL has no extra path such as `/docs`.
- Railway cannot find dependencies: confirm Root Directory is `backend`.
- Railway does not start: use `uvicorn main:app --host 0.0.0.0 --port $PORT`.

## Assignment submission checklist
- [ ] GitHub repository link
- [ ] Live backend `/docs` link
- [ ] Live Streamlit frontend link
- [ ] LinkedIn post link
- [ ] Screenshot of the working app
