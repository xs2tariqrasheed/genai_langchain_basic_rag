from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
import uuid
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
CHROMA_PERSIST_DIR = "./chroma_db"

# Initialize embeddings and vector store
embeddings = OpenAIEmbeddings()
vector_store = None

# Request/Response models
class ChatRequest(BaseModel):
    question: str
    document_id: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str

class DocumentInfo(BaseModel):
    id: str
    name: str

# Global RAG chain
rag_chain = None
current_document_id = None

def get_vector_store(document_id: str = None):
    """Get or create vector store for a document"""
    global vector_store
    persist_dir = f"{CHROMA_PERSIST_DIR}_{document_id}" if document_id else CHROMA_PERSIST_DIR
    
    if os.path.exists(persist_dir) and os.listdir(persist_dir):
        vector_store = Chroma(
            persist_directory=persist_dir,
            embedding_function=embeddings
        )
    else:
        vector_store = None
    
    return vector_store

def create_rag_chain(vector_store):
    """Create RAG chain with retriever using LCEL"""
    if vector_store is None:
        return None
    
    llm = ChatOpenAI(temperature=0)
    
    # Create retriever
    retriever = vector_store.as_retriever(search_kwargs={"k": 3})
    
    # Create prompt template
    prompt = ChatPromptTemplate.from_template("""Use the following pieces of context to answer the question at the end.
If you don't know the answer, just say that you don't know, don't try to make up an answer.

Context: {context}

Question: {question}

Answer:""")
    
    # Format documents function
    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)
    
    # Create RAG chain using LCEL
    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    
    return chain

@app.get("/")
def read_root():
    return {"message": "LangChain RAG API"}

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    """Upload PDF and create vector store"""
    global rag_chain, current_document_id
    
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Generate unique document ID
    document_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{document_id}_{file.filename}"
    
    # Save file
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Load and split PDF
    loader = PyPDFLoader(str(file_path))
    documents = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    splits = text_splitter.split_documents(documents)
    
    # Create vector store
    persist_dir = f"{CHROMA_PERSIST_DIR}_{document_id}"
    vector_store = Chroma.from_documents(
        documents=splits,
        embedding=embeddings,
        persist_directory=persist_dir
    )
    
    # Create RAG chain
    rag_chain = create_rag_chain(vector_store)
    current_document_id = document_id
    
    return {
        "document_id": document_id,
        "filename": file.filename,
        "message": "PDF uploaded and processed successfully"
    }

@app.get("/documents", response_model=List[DocumentInfo])
def list_documents():
    """List all available documents"""
    documents = []
    
    # Scan for ChromaDB directories to find document IDs
    base_dir = Path(".")
    for chroma_dir in base_dir.glob(f"{CHROMA_PERSIST_DIR}_*"):
        if chroma_dir.is_dir():
            # Extract document_id from directory name
            # chroma_dir.name is just the directory name (e.g., "chroma_db_abc123")
            # so we need to remove "chroma_db_" prefix
            doc_id = chroma_dir.name.replace("chroma_db_", "")
            
            # Find corresponding PDF file
            pdf_files = list(UPLOAD_DIR.glob(f"{doc_id}_*.pdf"))
            if pdf_files:
                # Extract original filename
                pdf_file = pdf_files[0]
                # Remove document_id_ prefix and .pdf extension
                doc_name = pdf_file.stem.replace(f"{doc_id}_", "")
                documents.append(DocumentInfo(id=doc_id, name=doc_name))
            else:
                # If no PDF found, use document ID as name
                documents.append(DocumentInfo(id=doc_id, name=f"Document {doc_id[:8]}"))
    
    return documents

@app.post("/select-document/{document_id}")
def select_document(document_id: str):
    """Select an existing document"""
    global rag_chain, current_document_id
    
    vector_store = get_vector_store(document_id)
    if vector_store is None:
        raise HTTPException(status_code=404, detail="Document not found")
    
    rag_chain = create_rag_chain(vector_store)
    current_document_id = document_id
    
    return {"message": f"Document {document_id} selected", "document_id": document_id}

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """Chat with the document using RAG"""
    global rag_chain, current_document_id
    
    # Use document_id from request, or fall back to currently selected document
    document_id = request.document_id or current_document_id
    
    if document_id is None:
        raise HTTPException(status_code=400, detail="No document specified. Please provide document_id or upload/select a document first.")
    
    # Load the vector store and create RAG chain for the specified document
    # Always reload if document_id is provided or if current chain doesn't match
    if document_id and (rag_chain is None or current_document_id != document_id):
        vector_store = get_vector_store(document_id)
        if vector_store is None:
            # Check if directory exists for better error message
            persist_dir = f"{CHROMA_PERSIST_DIR}_{document_id}"
            if not os.path.exists(persist_dir):
                raise HTTPException(status_code=404, detail=f"Document {document_id} not found. The vector store directory does not exist.")
            elif not os.listdir(persist_dir):
                raise HTTPException(status_code=404, detail=f"Document {document_id} not found. The vector store directory is empty.")
            else:
                raise HTTPException(status_code=404, detail=f"Document {document_id} not found. Unable to load vector store.")
        rag_chain = create_rag_chain(vector_store)
        current_document_id = document_id
    
    # Ensure we have a RAG chain
    if rag_chain is None:
        raise HTTPException(status_code=400, detail="No document loaded. Please upload or select a document first.")
    
    try:
        answer = rag_chain.invoke(request.question)
        return ChatResponse(answer=answer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3001)

