<div align="center">

# 📄 Document Question Answering System

### Upload a PDF, ask questions, get back the most relevant excerpts — pure retrieval, no LLM required.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.5-F7931E?logo=scikitlearn&logoColor=white)
![pdfplumber](https://img.shields.io/badge/pdfplumber-0.11-D32F2F)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

[Overview](#-overview) • [Features](#-features) • [How It Works](#-how-it-works) • [Getting Started](#-getting-started) • [API Reference](#-api-reference)

</div>

---

## 📌 Overview

A lightweight document Q&A engine: upload any PDF, extract its text, and ask
natural-language questions about its content. Answers are returned as the
most relevant text excerpts using classic information-retrieval techniques —
**TF-IDF vectorization + cosine similarity** — with no LLM dependency, no
API cost, and no internet connection required.

Built as part of the **Calder AI/ML Internship** project assignment.

## ✨ Features

- 📤 **PDF upload via REST API** — drag and drop any document
- ✂️ **Smart chunking with overlap** — preserves context across chunk boundaries
- 🔍 **TF-IDF + cosine similarity search** — fast, explainable, zero-cost retrieval
- 🎯 **Relevance scoring** on every returned excerpt
- 🚫 **Graceful "no answer found"** handling instead of guessing
- 📦 **Single-document scope** per the spec — clean and predictable

## 🧠 How It Works

```mermaid
flowchart TD
    A[📄 PDF Upload] --> B[pdfplumber Text Extraction]
    B --> C["Chunking<br/>(400 words, 80-word overlap)"]
    C --> D[TF-IDF Vectorization of Chunks]
    E[❓ User Question] --> F[TF-IDF Vector]
    D --> G[Cosine Similarity Search]
    F --> G
    G --> H{Score ≥ Threshold?}
    H -->|No| I["🤷 'No relevant content found'"]
    H -->|Yes| J["🏆 Top-K Relevant Excerpts<br/>+ relevance scores"]
```

## 🛠️ Tech Stack

| Component     | Technology                                |
| ------------- | ----------------------------------------- |
| API Framework | FastAPI + Uvicorn                         |
| PDF Parsing   | pdfplumber                                |
| Retrieval     | scikit-learn (TF-IDF + cosine similarity) |

## 📁 Project Structure

```
document-qa-system/
├── qa_engine.py       # PDF extraction, chunking, retrieval logic
├── app.py             # FastAPI application
├── requirements.txt
└── README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.10+

### Installation

```bash
git clone https://github.com/<your-username>/document-qa-system.git
cd document-qa-system

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### Run the API

```bash
uvicorn app:app --reload
```

Open **http://127.0.0.1:8000/docs** for interactive Swagger documentation.

## 📡 API Reference

| Method   | Endpoint    | Description                                  |
| -------- | ----------- | -------------------------------------------- |
| `GET`  | `/`       | Health check + currently loaded document     |
| `POST` | `/upload` | Upload and index a PDF (multipart/form-data) |
| `POST` | `/ask`    | Ask a question about the loaded document     |

### 1. Upload a PDF

```bash
curl -X POST http://127.0.0.1:8000/upload \
  -F "file=@/path/to/your/document.pdf"
```

```json
{ "document": "document.pdf", "chunks_indexed": 12 }
```

### 2. Ask a question

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the submission deadline?", "top_k": 3}'
```

```json
{
  "question": "What is the submission deadline?",
  "answer_found": true,
  "excerpts": [
    { "excerpt": "...relevant text from the document...", "relevance_score": 0.41 }
  ]
}
```

## 🧩 Design Notes

- **Single-document scope**: each `/upload` call replaces the previously indexed document, matching the spec's single-document querying requirement.
- **Overlapping chunks** avoid losing context at chunk boundaries.
- **No embeddings/LLM by design** — this project demonstrates classic IR techniques. See the companion [`rag-faq-chatbot`](https://github.com/<your-username>/rag-faq-chatbot) project for the embeddings + vector search + LLM version.

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built by: Ahmed Raza** · [GitHub](https://github.com/ahmed-raza19) · [LinkedIn](https://www.linkedin.com/in/ahmed-raza-baa81b299/)

</div>
