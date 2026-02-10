Ultra Doc Intelligence

AI-powered system for semantic retrieval and structured extraction from logistics documents using Retrieval-Augmented Generation (RAG).

Key Features

Intelligent document chunking

Vector search with semantic retrieval

Grounded LLM responses

Confidence scoring

Structured shipment extraction

Persistent vector store

Containerized deployment

Architecture


Streamlit UI
     ↓
FastAPI Backend
     ↓
Embedding Model
     ↓
Chroma Vector DB
     ↓
LLM Answer Generation

Tech Stack

FastAPI

Streamlit

OpenAI

ChromaDB

PyMuPDF

Docker

Running Locally
pip install -r requirements.txt
uvicorn app.main:app --reload
streamlit run ui/app.py

Design Decisions

ChromaDB chosen for persistent vector storage

Confidence scoring added for answer transparency

Strict prompting prevents hallucinations

Modular backend enables production deployment

Future Improvements

Multi-document indexing

Async ingestion

Hybrid search

Authentication

Cloud deployment