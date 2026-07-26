# Secure Document Query System using RAG Pipeline

A secure, multi-tenant document query system built for the AI & Automation Internship 
technical assessment. Users can upload documents, and the system answers natural 
language questions based on the document content — while ensuring strict data isolation 
between customers and masking sensitive information (PII).

## Problem Statement

Organizations handle large volumes of customer documents (contracts, financial data, 
personal records). This project builds a prototype that:
- Accepts document uploads
- Answers user queries based on document content using RAG (Retrieval-Augmented Generation)
- Ensures strict data isolation between different customers
- Masks sensitive information (passwords, client IDs, PII) before storage

## Tech Stack

| Component | Technology |
|---|---|
| Backend | Flask (Python) |
| Embeddings | Sentence-Transformers (`all-MiniLM-L6-v2`) |
| Vector Database | ChromaDB (per-customer isolated collections) |
| LLM | Ollama (local, `phi3` model) |
| PII Masking | Regex + spaCy NER |
| Document Parsing | pypdf |

All tools used are **free and run locally** — no external API keys or costs required.

## Architecture

**Upload Flow:**
Document Upload -> Text Extraction (pypdf) -> PII Masking (regex + spaCy) -> Chunking -> Embeddings (Sentence-Transformers) -> ChromaDB (isolated per customer_id)

**Query Flow:**
User Query + customer_id -> Embed Query -> Search ONLY within that customer's ChromaDB collection -> Retrieve relevant chunks -> Ollama (phi3) generates answer -> Return masked, grounded answer

## Key Design Decisions

- **Data Isolation:** Each customer gets a separate ChromaDB collection 
  (`customer_<id>`). Queries are always scoped to the requesting customer's 
  collection only, preventing any cross-customer data leakage. This was tested 
  explicitly (see Testing section).
- **PII Masking Before Storage:** Sensitive data (emails, phone numbers, passwords, 
  client IDs, names) is masked *before* it is embedded and stored — so even the 
  vector database never holds raw sensitive data.
- **Local LLM:** Used Ollama with `phi3` instead of a paid API, keeping the solution 
  cost-free and self-contained. Initially tested with `llama3.2:1b` but switched to 
  `phi3` for better reasoning quality on retrieved context.
- **Chunking with Overlap:** Used 800-character chunks with 100-character overlap to 
  avoid splitting important information across chunk boundaries.

## Setup Instructions

### Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com) installed locally

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd secure-doc-rag-system

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Pull the local LLM model
ollama pull phi3
```

### Running the App

```bash
python app.py
```

Server runs at `http://127.0.0.1:5000`

## API Endpoints

### 1. Upload Document
`POST /upload`

Form-data:
- `file`: PDF file
- `customer_id`: string (e.g., `cust001`)

**Response:**
```json
{
  "message": "Document processed and stored successfully",
  "customer_id": "cust001",
  "chunks_stored": 2
}
```

### 2. Query Document
`POST /query`

JSON body:
```json
{
  "customer_id": "cust001",
  "query": "What subscription plan does this customer have?"
}
```

**Response:**
```json
{
  "customer_id": "cust001",
  "query": "What subscription plan does this customer have?",
  "answer": "The customer has the Premium subscription plan which includes priority support, advanced analytics, and unlimited storage."
}
```

## Testing — Data Isolation Verification

To verify strict data isolation, two separate customer documents were uploaded 
(`cust001` and `cust002`), each with different subscription details. Cross-queries 
confirmed:
- Querying with `cust001` only returned `cust001`'s data — no leakage from `cust002`
- Querying with `cust002` only returned `cust002`'s data — no leakage from `cust001`

## Limitations & Future Improvements

- Currently supports PDF files only; could be extended to support .docx, .txt
- PII masking uses regex + spaCy NER, which covers common patterns but could be 
  enhanced with a dedicated PII-detection model for edge cases
- No authentication layer yet — in production, customer_id would come from an 
  authenticated session, not a request parameter
- Could add a simple frontend UI for easier document upload and querying
- Could deploy the local LLM setup to a cloud environment with GPU support for 
  faster inference

## Author

Prashant Solanki