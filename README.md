# 🍲 Recipe Assistant API

An AI-powered Recipe Assistant built using **FastAPI, Ollama, and ChromaDB**. It allows users to upload recipe PDFs and ask questions about their contents using Retrieval-Augmented Generation (RAG).

## 🚀 Features

- **PDF Upload:** Upload recipe documents in PDF format.
- **Text Extraction:** Extract recipe information using PyPDF.
- **Text Embeddings:** Convert extracted content into vector embeddings using Nomic.
- **Vector Database:** Store and retrieve recipe information using ChromaDB.
- **AI-Powered Answers:** Generate contextual responses using Ollama and Llama 3.2.
- **REST API:** Interact with the application through FastAPI endpoints.
- **Interactive Interface:** Gradio-based user interface.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming Language |
| FastAPI | Backend API Development |
| Ollama | Local LLM Integration |
| Llama 3.2 | Language Model |
| Nomic Embeddings | Text Embeddings |
| ChromaDB | Vector Database |
| PyPDF | PDF Text Extraction |
| Gradio | User Interface |
| Uvicorn | API Server |

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/k1310komal/Recipe-Assistant-API.git
cd Recipe-Assistant-API
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install fastapi uvicorn ollama chromadb gradio pypdf
```

### 4. Install and Run Ollama

Download Ollama from [Ollama](https://ollama.com/).

Pull the required models:

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

Make sure the Ollama service is running.

## ▶️ Run the Application

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

Open the API documentation in your browser:

```text
http://127.0.0.1:8000/docs
```

## 🔗 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/upload-recipe` | Upload recipe PDF documents |
| POST | `/ask-recipe` | Ask questions about uploaded recipes |

*Refer to the FastAPI Swagger documentation for request parameters and response formats.*

## 🔄 Project Workflow

1. Upload a recipe PDF.
2. Extract text from the PDF.
3. Generate text embeddings.
4. Store embeddings in ChromaDB.
5. Submit a recipe-related question.
6. Retrieve relevant information through vector similarity search.
7. Generate an AI-powered response using Ollama.

## 📂 Project Structure

```text
Recipe-Assistant-API/
│
├── main.py
├── Indian_Vegetarian_Recipes.pdf
└── README.md
```

## 🎯 Project Objective

The objective of this project is to develop an intelligent recipe assistant that uses Large Language Models and Retrieval-Augmented Generation to retrieve relevant recipe information and provide context-aware answers from uploaded PDF documents.

## 👩‍💻 Author

**Komal Suresh Mali**

GitHub: [@k1310komal](https://github.com/k1310komal)

---

⭐ If you find this project useful, feel free to explore the repository!
