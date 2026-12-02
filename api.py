import os
import uuid
import pymupdf
import faiss
import numpy as np


import re

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="PDF RAG Chatbot")

# Initialize AI models
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

LLM_MODEL = "openai/gpt-oss-20b"

# Store uploaded document indexes in memory
documents = {}


# 1. Extract text from PDF
def extract_pdf(file_path):

    pdf = fitz.open(file_path)

    pages = []

    for page_number, page in enumerate(pdf):

        text = page.get_text()

        if text.strip():
            pages.append({
                "text": text,
                "page": page_number + 1
            })

    pdf.close()

    return pages


# 2. Split text into chunks
# def split_text(pages, chunk_size=800, overlap=150):

    chunks = []

    for page in pages:

        text = page["text"]

        start = 0

        while start < len(text):

            end = start + chunk_size

            chunk = text[start:end].strip()

            if chunk:
                chunks.append({
                    "text": chunk,
                    "page": page["page"]
                })

            start += chunk_size - overlap

    return chunks


def split_text(pages, chunk_size=1200, overlap=200):

    chunks = []

    for page in pages:

        text = page["text"]

        # Clean unnecessary whitespace
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)

        paragraphs = [
            p.strip()
            for p in text.split("\n")
            if p.strip()
        ]

        current_chunk = ""

        for paragraph in paragraphs:

            # Handle paragraphs larger than chunk size
            if len(paragraph) > chunk_size:

                if current_chunk:
                    chunks.append({
                        "text": current_chunk.strip(),
                        "page": page["page"]
                    })
                    current_chunk = ""

                start = 0

                while start < len(paragraph):

                    end = start + chunk_size

                    chunks.append({
                        "text": paragraph[start:end].strip(),
                        "page": page["page"]
                    })

                    start += chunk_size - overlap

                continue

            if len(current_chunk) + len(paragraph) > chunk_size:

                chunks.append({
                    "text": current_chunk.strip(),
                    "page": page["page"]
                })

                # Preserve some context from the previous chunk
                current_chunk = current_chunk[-overlap:] + "\n"

            current_chunk += paragraph + "\n"

        if current_chunk.strip():

            chunks.append({
                "text": current_chunk.strip(),
                "page": page["page"]
            })

    return chunks



# 3. Generate embeddings and create FAISS index
def create_vector_store(chunks):

    texts = [chunk["text"] for chunk in chunks]

    embeddings = embedding_model.encode(
        texts,
        normalize_embeddings=True
    )

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    return index


# 4. Upload PDF API
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    content = await file.read()

    # if not content or len(content) > 20 * 1024 * 1024:
    #     raise HTTPException(
    #         status_code=400,
    #         detail="PDF is empty or exceeds 20 MB"
    #     )

    MAX_FILE_SIZE = 150 * 1024 * 1024  # 150 MB

    if not content:
        raise HTTPException(
            status_code=400,
            detail="PDF file is empty"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="PDF exceeds the maximum allowed size of 150 MB"
        )

    doc_id = str(uuid.uuid4())

    os.makedirs("uploads", exist_ok=True)

    file_path = f"uploads/{doc_id}.pdf"

    try:
        with open(file_path, "wb") as f:
            f.write(content)

        pages = extract_pdf(file_path)

        if not pages:
            raise HTTPException(
                status_code=400,
                detail="No readable text found in PDF. Scanned PDFs need OCR."
            )

        chunks = split_text(pages)

        index = create_vector_store(chunks)

        documents[doc_id] = {
            "index": index,
            "chunks": chunks,
            "filename": file.filename
        }

        return {
            "message": "PDF uploaded successfully",
            "doc_id": doc_id,
            "filename": file.filename,
            "total_chunks": len(chunks)
        }

    except Exception:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise


# Request body for asking questions
class QuestionRequest(BaseModel):
    doc_id: str
    question: str


# 5. Retrieve relevant chunks
# def retrieve_context(doc_id, question, top_k=4):

#     document = documents.get(doc_id)

#     if not document:
#         raise HTTPException(
#             status_code=404,
#             detail="Document not found. Upload it again."
#         )

#     query_embedding = embedding_model.encode(
#         [question],
#         normalize_embeddings=True
#     )

#     query_embedding = np.asarray(
#         query_embedding,
#         dtype="float32"
#     )

#     scores, indices = document["index"].search(
#         query_embedding,
#         min(top_k, len(document["chunks"]))
#     )

#     results = []

#     for score, idx in zip(scores[0], indices[0]):

#         if idx == -1:
#             continue

#         chunk = document["chunks"][int(idx)]

#         results.append({
#             "text": chunk["text"],
#             "page": chunk["page"],
#             "score": float(score)
#         })

#     return results




def retrieve_context(doc_id, question, top_k=8):

    document = documents.get(doc_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found. Upload it again."
        )

    chunks = document["chunks"]
    index = document["index"]

    # Generate question embedding
    query_embedding = embedding_model.encode(
        [question],
        normalize_embeddings=True
    )

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    # Semantic search
    search_count = min(20, len(chunks))

    scores, indices = index.search(
        query_embedding,
        search_count
    )

    semantic_scores = {}

    for score, idx in zip(scores[0], indices[0]):

        if idx != -1:
            semantic_scores[int(idx)] = float(score)

    # Extract useful keywords
    stop_words = {
        "what", "is", "the", "a", "an", "of",
        "in", "on", "to", "for", "and", "are",
        "was", "were", "tell", "me", "about",
        "name", "title", "give", "please"
    }

    words = re.findall(
        r"\b[a-zA-Z0-9]+\b",
        question.lower()
    )

    keywords = {
        word for word in words
        if word not in stop_words
    }

    # Identify exact chapter or part references
    anchors = re.findall(
        r"\b(?:chapter|part)\s+\d+\b",
        question.lower()
    )

    results = []

    for idx, chunk in enumerate(chunks):

        text = chunk["text"].lower()

        # Keyword matching
        matched_words = sum(
            1 for word in keywords
            if re.search(
                r"\b" + re.escape(word) + r"\b",
                text
            )
        )

        keyword_score = (
            matched_words / max(len(keywords), 1)
        )

        # Exact chapter/part matching
        anchor_score = sum(
            1 for anchor in anchors
            if anchor in text
        )

        semantic_score = semantic_scores.get(idx, 0.0)

        # Combined score
        final_score = (
            0.65 * semantic_score
            + 0.20 * keyword_score
            + 0.15 * min(anchor_score, 1)
        )

        if semantic_score > 0 or keyword_score > 0:
            results.append({
                "text": chunk["text"],
                "page": chunk["page"],
                "score": final_score
            })

    # Sort by combined relevance
    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]



# 6. Generate answer using Groq

@app.post("/ask")
def ask_question(request: QuestionRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    # Step 1: Retrieve relevant PDF chunks
    results = retrieve_context(
        request.doc_id,
        request.question
    )

    # Step 2: Prepare document context
    context = "\n\n".join(
        [
            f"Page {item['page']}: {item['text']}"
            for item in results
        ]
    )

    # Step 3: Define improved system prompt
    system_prompt = """
    You are an intelligent PDF question-answering assistant.

    Your job is to answer questions accurately using the
    provided PDF context.

    Instructions:

    1. Carefully read all the provided context.
    2. Answer specific questions about chapters, parts,
       headings, definitions, names and dates.
    3. If a chapter or part title is present, return its
       exact title.
    4. Do not ignore headings or section titles.
    5. Combine information from multiple chunks when needed.
    6. Always mention relevant PDF page numbers.
    7. Do not invent information.
    8. If the answer genuinely does not exist in the
       provided context, say you could not find it.

    Provide clear and direct answers.
    """


    # Step 4: Send context and question to Groq
    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": f"""
    DOCUMENT CONTEXT:

    {context}

    QUESTION:

    {request.question}

    Find the exact answer from the context.
    """
            }
        ],
        temperature=0.1
    )

    # Step 5: Extract AI answer
    answer = response.choices[0].message.content

    # Step 6: Return answer and sources
    return {
        "answer": answer,
        "sources": [
            {
                "page": item["page"],
                "score": item["score"]
            }
            for item in results
        ]
    }


# Health check API
@app.get("/")
def home():
    return {
        "message": "PDF RAG Chatbot API is running",
        "status": "success"
    }

