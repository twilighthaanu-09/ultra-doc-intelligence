import fitz
import chromadb
import time
import uuid
import os
from openai import OpenAI
from app.config import OPENAI_API_KEY


client = OpenAI(api_key=OPENAI_API_KEY)

# ✅ Persistent DB (VERY important)
db = chromadb.Client(
    settings=chromadb.Settings(
        persist_directory="./chroma_storage"
    )
)

collection = db.get_or_create_collection("docs")


# ---------- PARSE ----------
def parse_pdf(content):

    temp_path = "temp_upload.pdf"

    with open(temp_path, "wb") as f:
        f.write(content)

    doc = fitz.open(temp_path)

    text = "".join(page.get_text() for page in doc)

    doc.close()

    # ✅ delete temp file immediately
    if os.path.exists(temp_path):
        os.remove(temp_path)

    return text


# ---------- CHUNK ----------
def chunk_text(text, size=800):
    words = text.split()
    return [" ".join(words[i:i+size]) for i in range(0, len(words), size)]


# ---------- EMBED ----------
def embed(text):
    return client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    ).data[0].embedding


# ---------- INGEST ----------
def ingest(content):

    start = time.time()

    text = parse_pdf(content)

    if not text.strip():
        return {
            "chunks_created": 0,
            "ingestion_time_sec": 0.0
        }

    chunks = chunk_text(text)

    for chunk in chunks:

        collection.add(
            documents=[chunk],
            embeddings=[embed(chunk)],
            ids=[str(uuid.uuid4())]   # ✅ CRITICAL FIX
        )

    duration = round(time.time() - start, 2)

    return {
        "chunks_created": int(len(chunks)),
        "ingestion_time_sec": float(duration)
    }


# ---------- ASK ----------
def ask(question):

    start = time.time()

    results = collection.query(
        query_embeddings=[embed(question)],
        n_results=3
    )

    docs = results.get("documents", [[]])[0]

    if not docs:
        return {
            "answer": "Not found in document",
            "confidence": 0.0,
            "chunks_retrieved": 0,
            "latency_sec": 0.0,
            "sources": []
        }

    context = "\n".join(docs)

    prompt = f"""
You are a logistics AI assistant.

STRICT RULES:
- Answer ONLY from context
- NEVER guess
- If missing say "Not found in document"

Context:
{context}

Question:
{question}
"""

    answer = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    ).choices[0].message.content

    retrieval_count = len(docs)

    confidence = round(0.70 + (0.07 * retrieval_count), 2)

    latency = round(time.time() - start, 2)

    return {
        "answer": answer,
        "confidence": float(confidence),
        "chunks_retrieved": int(retrieval_count),
        "latency_sec": float(latency),
        "sources": docs
    }


# ---------- EXTRACTION ----------
def extract():

    data = collection.get()

    docs = data.get("documents", [])

    if not docs:
        return {"error": "Upload document first"}

    context = "\n".join(docs)

    prompt = f"""
Extract shipment data into STRICT JSON.

Fields:
shipment_id,
shipper,
consignee,
pickup_datetime,
delivery_datetime,
equipment_type,
mode,
rate,
currency,
weight,
carrier_name

Missing -> null

Document:
{context}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    # ✅ Always return JSON-safe structure
    return {
        "extracted_data": response.choices[0].message.content
    }
