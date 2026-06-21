"""
Document QA engine: extracts text from a PDF, splits it into overlapping
chunks, and answers questions using TF-IDF keyword similarity search
(no LLM, no embeddings — pure retrieval as required by the spec).
"""

import re

import pdfplumber
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def extract_text_from_pdf(file_path: str) -> str:
    pages_text = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            pages_text.append(text)
    return "\n".join(pages_text)


def chunk_text(text: str, chunk_size: int = 100, overlap: int = 20) -> list:
    """
    Chunk text by sentences first, then combine sentences into ~100-word chunks.
    This preserves semantic boundaries better than pure word splitting.
    """
    # Split into sentences
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    sentences = [s.strip() for s in sentences if s.strip()]

    if not sentences:
        return []

    chunks = []
    current_chunk = []
    current_word_count = 0

    for sentence in sentences:
        word_count = len(sentence.split())

        # If adding this sentence would exceed chunk_size, save current chunk
        if current_word_count + word_count > chunk_size and current_chunk:
            chunks.append(" ".join(current_chunk))
            # Start new chunk with overlap: keep last sentence(s)
            current_chunk = [sentence]
            current_word_count = word_count
        else:
            current_chunk.append(sentence)
            current_word_count += word_count

    # Add final chunk
    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks


class DocumentQAEngine:
    def __init__(self):
        self.chunks = []
        self.vectorizer = None
        self.chunk_vectors = None
        self.document_name = None

    def load_pdf(self, file_path: str, document_name: str = None):
        text = extract_text_from_pdf(file_path)
        self.chunks = chunk_text(text)
        self.document_name = document_name or file_path

        if not self.chunks:
            raise ValueError("No extractable text found in this PDF.")

        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.chunk_vectors = self.vectorizer.fit_transform(self.chunks)
        return {"document": self.document_name, "chunks_indexed": len(self.chunks)}

    def is_ready(self) -> bool:
        return self.vectorizer is not None and self.chunk_vectors is not None

    def ask(self, question: str, top_k: int = 3, min_score: float = 0.15) -> dict:
        if not self.is_ready():
            raise RuntimeError("No document has been loaded yet. Upload a PDF first.")

        question_vector = self.vectorizer.transform([question])
        scores = cosine_similarity(question_vector, self.chunk_vectors)[0]

        ranked_indices = scores.argsort()[::-1][:top_k]
        results = []
        for index in ranked_indices:
            if scores[index] >= min_score:
                results.append(
                    {
                        "excerpt": self.chunks[index],
                        "relevance_score": round(float(scores[index]), 3),
                    }
                )

        if not results:
            return {
                "question": question,
                "answer_found": False,
                "message": "No relevant content found in the document for this question.",
                "excerpts": [],
            }

        return {
            "question": question,
            "answer_found": True,
            "excerpts": results,
        }
