import json
import re
from pathlib import Path


def extract_text(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        from pypdf import PdfReader
        import io
        reader = PdfReader(io.BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return content.decode("utf-8", errors="ignore")


def terms(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-zA-Z0-9]{2,}", text.lower())}

class DocumentStore:
    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.index_path = self.data_dir / "documents.json"
        self.documents = self._load()

    def _load(self):
        if self.index_path.exists():
            try:
                return json.loads(self.index_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return []
        return []

    def _save(self):
        self.index_path.write_text(json.dumps(self.documents, ensure_ascii=False, indent=2), encoding="utf-8")

    def add_document(self, filename: str, text: str):
        chunks = [text[i:i+900] for i in range(0, len(text), 750)]
        self.documents = [d for d in self.documents if d["filename"] != filename]
        for chunk in chunks:
            if chunk.strip():
                self.documents.append({"filename": filename, "text": chunk})
        self._save()

    def list_documents(self):
        names = sorted({d["filename"] for d in self.documents})
        return [{"filename": n, "chunks": sum(1 for d in self.documents if d["filename"] == n)} for n in names]

    def has_documents(self):
        return bool(self.documents)

    def retrieve(self, query: str, top_k: int = 4):
        query_terms = terms(query)
        scored = []
        for doc in self.documents:
            doc_terms = terms(doc["text"])
            score = len(query_terms & doc_terms)
            if score:
                scored.append((score, doc))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [doc for _, doc in scored[:top_k]]

    def delete_document(self, filename: str):
        old_count = len(self.documents)
        self.documents = [d for d in self.documents if d["filename"] != filename]
        if len(self.documents) == old_count:
            return False
        self._save()
        return True
