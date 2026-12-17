
import ollama
import chromadb
import gradio as gr
import uuid

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from pypdf import PdfReader
from io import BytesIO


app = FastAPI(title="Recipe Assistant API")

LLM_MODEL = "llama3.2:3b"
EMBED_MODEL = "nomic-embed-text"

client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="recipe_collection"
)


def split_text(text, chunk_size=500, overlap=100):
    chunks = []

    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def generate_embedding(text):
    response = ollama.embed(
        model=EMBED_MODEL,
        input=text
    )

    return response["embeddings"][0]


def process_pdf(pdf_bytes, filename):

    try:
        pdf = PdfReader(BytesIO(pdf_bytes))

        text = ""

        for page in pdf.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

        if not text.strip():
            raise ValueError(
                "No readable text found in the PDF."
            )

        chunks = split_text(text)

        if not chunks:
            raise ValueError(
                "Unable to create text chunks from PDF."
            )

        embeddings = [
            generate_embedding(chunk)
            for chunk in chunks
        ]

        ids = [
            str(uuid.uuid4())
            for _ in chunks
        ]

        collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=[
                {"filename": filename}
                for _ in chunks
            ]
        )

        return {
            "filename": filename,
            "total_chunks": len(chunks),
            "message": "Recipe PDF uploaded successfully."
        }

    except Exception as e:
        raise ValueError(str(e))


def get_recipe_answer(question):

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if collection.count() == 0:
        raise ValueError(
            "Please upload a recipe PDF first."
        )

    question_embedding = generate_embedding(question)

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(3, collection.count())
    )

    documents = results.get("documents", [[]])[0]

    if not documents:
        raise ValueError(
            "No relevant recipe information found."
        )

    context = "\n\n".join(documents)

    prompt = f"""
You are a helpful Recipe Assistant.

Answer the user's question using only the recipe
information provided in the context.

If the answer is not available in the context,
clearly say that the uploaded recipe document
does not contain that information.

Context:
{context}

Question:
{question}

Answer:
"""

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    answer = response["message"]["content"]

    return {
        "question": question,
        "answer": answer,
        "retrieved_chunks": documents
    }


# -------------------------------
# API: Upload Recipe PDF
# -------------------------------

@app.post("/upload-recipe")
async def upload_recipe(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    pdf_bytes = await file.read()

    if not pdf_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded PDF is empty."
        )

    try:
        result = process_pdf(
            pdf_bytes,
            file.filename
        )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# -------------------------------
# API: Ask Recipe Question
# -------------------------------

class RecipeQuestion(BaseModel):
    question: str


@app.post("/ask-recipe")
async def ask_recipe(data: RecipeQuestion):

    try:
        result = get_recipe_answer(
            data.question
        )

        return result

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# -------------------------------
# Gradio Functions
# -------------------------------

def gradio_upload(pdf_file):

    if pdf_file is None:
        return "Please select a PDF file."

    try:
        with open(pdf_file, "rb") as f:
            pdf_bytes = f.read()

        result = process_pdf(
            pdf_bytes,
            pdf_file.split("\\")[-1]
        )

        return (
            f"Upload successful!\n"
            f"Filename: {result['filename']}\n"
            f"Total chunks: {result['total_chunks']}"
        )

    except Exception as e:
        return f"Error: {str(e)}"


def gradio_ask(question):

    try:
        result = get_recipe_answer(question)

        return result["answer"]

    except Exception as e:
        return f"Error: {str(e)}"


# -------------------------------
# Gradio Interface
# -------------------------------

with gr.Blocks(
    title="Recipe Assistant"
) as demo:

    gr.Markdown(
        "# Recipe Assistant\n"
        "Upload your recipe PDF and ask questions."
    )

    with gr.Tab("Upload Recipe"):

        pdf_input = gr.File(
            label="Upload Recipe PDF",
            file_types=[".pdf"],
            type="filepath"
        )

        upload_button = gr.Button(
            "Upload Recipe"
        )

        upload_output = gr.Textbox(
            label="Upload Status"
        )

        upload_button.click(
            fn=gradio_upload,
            inputs=pdf_input,
            outputs=upload_output
        )

    with gr.Tab("Ask Questions"):

        question_input = gr.Textbox(
            label="Enter your recipe question",
            placeholder="What are the ingredients for biryani?"
        )

        ask_button = gr.Button(
            "Ask Question"
        )

        answer_output = gr.Textbox(
            label="Recipe Answer",
            lines=6
        )

        ask_button.click(
            fn=gradio_ask,
            inputs=question_input,
            outputs=answer_output
        )


# -------------------------------
# Root API
# -------------------------------

@app.get("/")
async def home():

    return {
        "message": "Recipe Assistant API is running",
        "upload_endpoint": "/upload-recipe",
        "question_endpoint": "/ask-recipe",
        "gradio_interface": "/gradio",
        "documentation": "/docs"
    }


# -------------------------------
# Mount Gradio in FastAPI
# -------------------------------

app = gr.mount_gradio_app(
    app,
    demo,
    path="/gradio"
)
