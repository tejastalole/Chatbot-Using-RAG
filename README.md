# 🤖 RAG Based Chatbot

An AI-powered **Retrieval-Augmented Generation (RAG) Chatbot** built using Python, Streamlit, and FastAPI.

The application allows users to interact with an AI chatbot through a Streamlit interface while the FastAPI backend handles API requests and document-related processing.

## 🚀 Features

- RAG-based chatbot architecture.
- Interactive Streamlit user interface.
- FastAPI backend integration.
- Document upload support.
- AI-powered question answering.
- Separate frontend and backend execution.
- Python virtual environment for dependency management.

## 🛠️ Technologies Used

- Python
- Streamlit
- FastAPI
- Uvicorn
- RAG (Retrieval-Augmented Generation)
- LLM Integration

## 📁 Project Structure

```text
RAG BASED CHATBOT/
│
├── venv/                   # Python virtual environment
├── uploads/                # Uploaded documents
│
├── .env                    # Environment variables
├── api.py                  # FastAPI backend
├── app.py                  # Streamlit frontend
├── requirements.txt        # Project dependencies
├── README.md               # Project documentation
│
└── __pycache__/            # Python cache files
```

## ⚙️ Installation and Setup

Follow these steps to install and run the project on your local machine.

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate to the project directory:

```bash
cd "RAG BASED CHATBOT"
```

### Step 2: Create Virtual Environment

```bash
python3 -m venv venv
```

### Step 3: Activate Virtual Environment

For Ubuntu/Linux:

```bash
source venv/bin/activate
```

For Windows:

```bash
venv\Scripts\activate
```

### Step 4: Upgrade pip

```bash
python -m pip install --upgrade pip
```

### Step 5: Install Dependencies

Install all required packages from `requirements.txt`:

```bash
pip install -r requirements.txt
```

### Step 6: Configure Environment Variables

Create a `.env` file in the project root directory.

Add the environment variables required by your application.

Example:

```env
OPENAI_API_KEY=your_api_key_here
```

Replace the example with the actual API key and variable names used in your code.

**Important:** Never upload your actual API keys or `.env` file to GitHub.

## ▶️ Run the Application

The project has two components:

1. FastAPI Backend
2. Streamlit Frontend

You need to run both components in separate terminals.

### Terminal 1: Start FastAPI Backend

Activate your virtual environment:

```bash
source venv/bin/activate
```

Start the FastAPI server:

```bash
python -m uvicorn api:app --reload
```

Backend will be available at:

```text
http://127.0.0.1:8000
```

FastAPI Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

### Terminal 2: Start Streamlit Frontend

Activate your virtual environment:

```bash
source venv/bin/activate
```

Run the Streamlit application:

```bash
python -m streamlit run app.py
```

Frontend will be available at:

```text
http://localhost:8501
```

**Note:** Keep both terminals running while using the chatbot.

## 🔄 Run the Project Again

Whenever you reopen the project, follow these steps.

**Terminal 1 – Backend**

```bash
cd "RAG BASED CHATBOT"

source venv/bin/activate

pip install -r requirements.txt

python -m uvicorn api:app --reload
```

**Terminal 2 – Frontend**

```bash
cd "RAG BASED CHATBOT"

source venv/bin/activate

python -m streamlit run app.py
```

## 📦 Generate requirements.txt

If you install or update any Python packages, regenerate the requirements file:

```bash
pip freeze > requirements.txt
```

To install dependencies on another machine:

```bash
pip install -r requirements.txt
```

## 🔐 Security and Git Configuration

Create a `.gitignore` file:

```gitignore
venv/
__pycache__/
*.pyc
.env
uploads/
```

Do not upload API keys, private environment variables, or sensitive uploaded documents to GitHub.

## 🧠 What is RAG?

Retrieval-Augmented Generation (RAG) is an AI architecture that combines information retrieval with Large Language Models (LLMs).

It allows an AI chatbot to retrieve relevant information from external documents and use that information to generate context-aware answers.

### RAG Workflow

1. Upload documents.
2. Process and extract document content.
3. Retrieve relevant information based on the user's question.
4. Send the retrieved context to an LLM.
5. Generate an answer using the retrieved information.

## 👨‍💻 Author

**Tejas Talole**

Python Developer | AI & ML Enthusiast | ERPNext/Frappe Developer

---

⭐ If you find this project useful, consider giving it a star on GitHub!