import os
import chromadb
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader
from masking import mask_pii

# Load embedding model (this converts text into vectors)
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

# Setup ChromaDB - this is our vector database (stores locally in chroma_db folder)
chroma_client = chromadb.PersistentClient(path="./chroma_db")


def extract_text_from_pdf(file_path):
    """
    Extracts all text from a PDF file
    """
    reader = PdfReader(file_path)
    full_text = ""
    for page in reader.pages:
        full_text += page.extract_text() + "\n"
    return full_text


def chunk_text(text, chunk_size=800, overlap=100):
    """
    Splits text into chunks with some overlap so that 
    important information doesn't get cut between chunks.
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start = start + chunk_size - overlap  # move forward but overlap a bit
    return chunks


def get_customer_collection(customer_id):
    """
    Each customer gets their own separate collection in ChromaDB.
    This is how we ensure data isolation between customers.
    """
    collection_name = f"customer_{customer_id}"
    collection = chroma_client.get_or_create_collection(name=collection_name)
    return collection


def process_and_store_document(file_path, customer_id):
    """
    Main function: takes a PDF, extracts text, masks PII, 
    chunks it, creates embeddings, and stores in customer's collection
    """
    # Step 1: extract raw text from PDF
    raw_text = extract_text_from_pdf(file_path)

    # Step 2: mask sensitive info BEFORE storing anything
    masked_text = mask_pii(raw_text)

    # Step 3: split into chunks
    chunks = chunk_text(masked_text)

    # Step 4: get the collection for this specific customer (isolation)
    collection = get_customer_collection(customer_id)

    # Step 5: create embeddings and store each chunk
    for idx, chunk in enumerate(chunks):
        if chunk.strip() == "":
            continue  # skip empty chunks

        embedding = embedding_model.encode(chunk).tolist()

        collection.add(
            documents=[chunk],
            embeddings=[embedding],
            ids=[f"{customer_id}_chunk_{idx}"]
        )

    return len(chunks)

import requests
import json

def query_documents(query_text, customer_id, top_k=3):
    """
    Takes a user's question, searches only within their own documents,
    retrieves relevant chunks, and generates an answer using Ollama.
    """
    # Step 1: get this customer's collection (isolation enforced here)
    collection = get_customer_collection(customer_id)

    # Step 2: convert the query into an embedding
    query_embedding = embedding_model.encode(query_text).tolist()

    # Step 3: search for most similar chunks in THIS customer's collection only
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    retrieved_chunks = results['documents'][0] if results['documents'] else []
    print("DEBUG chunks:", retrieved_chunks)

    if not retrieved_chunks:
        return "No relevant documents found for this customer."

    # Step 4: build context from retrieved chunks
    context = "\n\n".join(retrieved_chunks)

    # Step 5: send to Ollama for answer generation
    prompt = f"""Answer the question based only on the context below. 
If the answer is not in the context, say you don't know.

Context:
{context}

Question: {query_text}

Answer:"""

    answer = call_ollama(prompt)
    return answer


def call_ollama(prompt, model="phi3"):
    """
    Sends a prompt to the local Ollama server and gets back a response.
    Ollama runs locally on http://localhost:11434
    """
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }

    response = requests.post(url, json=payload)
    result = response.json()
    return result.get("response", "Error: no response from model")

# quick test

if __name__ == "__main__":
    pass