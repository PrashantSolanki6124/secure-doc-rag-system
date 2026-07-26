from flask import Flask, request, jsonify
import os
from rag_pipeline import process_and_store_document, query_documents

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Secure Document Query System is running"})


@app.route("/upload", methods=["POST"])
def upload_document():
    """
    Expects: a file (PDF) and a customer_id in form-data
    """
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    customer_id = request.form.get("customer_id")

    if not customer_id:
        return jsonify({"error": "customer_id is required"}), 400

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    # save the uploaded file temporarily
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    try:
        num_chunks = process_and_store_document(file_path, customer_id)
        return jsonify({
            "message": "Document processed and stored successfully",
            "customer_id": customer_id,
            "chunks_stored": num_chunks
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/query", methods=["POST"])
def query_document():
    """
    Expects JSON: { "customer_id": "...", "query": "..." }
    """
    data = request.get_json()

    if not data or "customer_id" not in data or "query" not in data:
        return jsonify({"error": "customer_id and query are required"}), 400

    customer_id = data["customer_id"]
    query_text = data["query"]

    try:
        answer = query_documents(query_text, customer_id)
        return jsonify({
            "customer_id": customer_id,
            "query": query_text,
            "answer": answer
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)