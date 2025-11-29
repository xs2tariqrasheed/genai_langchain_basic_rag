# LangChain RAG Chatbot

A simple learning project demonstrating LangChain RAG (Retrieval-Augmented Generation) with PDF document chat.

## Prerequisites

### Run ChromaDB (Docker)

Start ChromaDB server using Docker:

```bash
docker run -d -p 8000:8000 ghcr.io/chroma-core/chroma:latest
```

ChromaDB will be available at `http://localhost:8000`

**Note:** If you're using ChromaDB as a Docker container, you may need to update the backend code to connect to the ChromaDB server instead of using embedded mode.

## Backend Setup

1. Create and activate a Python virtual environment:

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt when the virtual environment is active.

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create `.env` file:
```
OPENAI_API_KEY=your_openai_api_key_here
```

4. Run the backend:
```bash
python main.py
```

Backend runs on `http://localhost:8000`

**Note:** To deactivate the virtual environment later, simply run:
```bash
deactivate
```

## Frontend Setup

1. Navigate to client directory:
```bash
cd client
```

2. Install dependencies:
```bash
npm install
```

3. Run the frontend:
```bash
npm run dev
```

Frontend runs on `http://localhost:5173`

## Features

- Upload PDF documents
- Select from existing documents
- Chat with documents using RAG
- Simple and clean UI

## Tech Stack

**Backend:**
- FastAPI (latest)
- LangChain 1.1.0
- ChromaDB (latest)
- OpenAI (latest)
- LangChain Community, OpenAI, Chroma integrations

**Frontend:**
- React 19 + TypeScript
- Vite 6.0
- Modern UI

