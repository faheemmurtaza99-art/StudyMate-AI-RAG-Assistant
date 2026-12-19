# StudyMate Groq RAG
FastAPI + TF-IDF retrieval + Groq LLM + HTML frontend.
Set GROQ_API_KEY in environment variables. Optional: CHAT_MODEL.
Run: uvicorn main:app --host 0.0.0.0 --port 8000
Open / for the frontend and /docs for Swagger.
Endpoints: GET /health, GET /documents, POST /documents, POST /upload, DELETE /documents/{title}, POST /ask.
Documents are in memory and reset on restart. Sample data is fictional.
Deploy to Railway from GitHub with start command: uvicorn main:app --host 0.0.0.0 --port $PORT
Do not commit API keys. This demo has no authentication; secure it before public use.
