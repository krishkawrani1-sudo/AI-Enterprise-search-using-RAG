# AI-Powered Enterprise Search System using RAG

An AI-powered enterprise document search system that enables employees to retrieve relevant information from internal organizational documents using semantic search and Retrieval Augmented Generation (RAG).

## Overview

Organizations maintain large volumes of internal documents, including HR policies, leave policies, attendance guidelines, IT policies, and appraisal reports. Traditional keyword-based search systems often fail to understand the context and intent behind employee queries.

This project addresses that problem by implementing an intelligent enterprise search system that uses vector embeddings, semantic retrieval, and Large Language Models (LLMs) to provide context-aware answers from organizational documents.

The system also implements Role-Based Access Control (RBAC) to ensure users can access only the documents and information permitted by their assigned roles.

## Key Features

- **Semantic Search:** Retrieves relevant documents based on the meaning and context of user queries rather than exact keyword matches.
- **Retrieval Augmented Generation (RAG):** Generates context-aware responses using relevant information retrieved from internal documents.
- **Role-Based Access Control (RBAC):** Restricts document retrieval based on user roles and access permissions.
- **Document Ingestion:** Supports uploading and processing organizational documents.
- **Document Summarization:** Enables AI-powered summarization of document content.
- **Vector Search:** Uses FAISS to perform similarity searches over document embeddings.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Backend | Python, Node.js |
| LLM Integration | Groq API |
| AI Framework | LangChain |
| Embedding Model | Sentence Transformers |
| Vector Database | FAISS |
| Metadata Storage | MongoDB |
| Access Control | Role-Based Access Control (RBAC) |

## System Architecture

The system follows a Retrieval Augmented Generation (RAG) architecture.

### Document Ingestion Pipeline

1. Administrator uploads organizational documents.
2. Text is extracted from uploaded documents.
3. LangChain text splitters divide the extracted text into smaller chunks.
4. Sentence Transformers generate 384-dimensional vector embeddings for each chunk.
5. Embeddings are stored in the FAISS vector database.
6. Document metadata, text chunks, role information, and vector IDs are stored in MongoDB.

### Query Processing Pipeline

1. User submits a natural-language query.
2. The query is converted into a vector embedding.
3. FAISS retrieves semantically similar document chunks.
4. MongoDB applies role-based filtering to ensure authorized access.
5. Relevant document chunks are passed as context to the LLM through Groq API.
6. The LLM generates a context-aware response based on the retrieved information.

## Supported Document Categories

The system is designed to work with internal enterprise documents, including:

- HR Policy Documents
- Leave and Holiday Policies
- Attendance Policies
- Work From Home Policies
- IT Usage Policies
- Employee Appraisal Reports

## Project Structure

```text
enterprise-search/
│
├── backend/
│   ├── api/
│   ├── auth/
│   ├── ingestion/
│   ├── search/
│   ├── vectorstore/
│   ├── config.py
│   ├── main.py
│   ├── test_ingestion.py
│   └── test_phase3.py
│
├── frontend/
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

Make sure you have the following installed:

- Python
- Node.js and npm
- MongoDB
- Git

You will also need a Groq API key for LLM integration.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/enterprise-search.git

cd enterprise-search
```

### 2. Backend Setup

Create and activate a Python virtual environment:

```bash
python -m venv .venv
```

For Windows:

```bash
.venv\Scripts\activate
```

Install the required Python dependencies:

```bash
pip install -r requirements.txt
```

Configure the required environment variables and MongoDB connection settings in accordance with the backend configuration.

Start the backend server:

```bash
cd backend
uvicorn main:app --reload
```

### 3. Frontend Setup

Open a separate terminal from the project root directory:

```bash
cd frontend
npm install
npm start
```

The frontend should start using the development configuration defined in the project.

## Results

The implemented system aims to improve enterprise information retrieval through:

- Context-aware semantic search.
- AI-generated answers based on retrieved organizational documents.
- Role-based document access restrictions.
- Reduced manual effort in searching internal documentation.

## Future Enhancements

Potential improvements include:

- Multilingual document search and retrieval.
- Voice-based enterprise search.
- Real-time document ingestion and indexing.
- Integration with enterprise platforms and internal information systems.

