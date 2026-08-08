# 🧠 Doc_AI - Multi-Format Document QA System

An intelligent document QA system that allows you to upload multiple document formats and ask questions about their content using local AI models.

## ✨ Features

- 📄 **Multi-Format Support**: Upload PDF, DOCX, PPTX, XLSX, CSV, and TXT files
- 🔍 **Semantic Search**: Uses embeddings to find relevant content
- 💬 **Interactive Chat**: Natural conversation interface with your documents
- 🏠 **100% Local**: Runs completely offline using Ollama (no API costs)
- 📝 **Source References**: Shows which parts of documents were used for answers
- 🗑️ **File Management**: Upload, delete, and manage your documents
- 🎨 **Modern UI**: Clean, responsive Streamlit interface

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| **Frontend** | Streamlit |
| **LLM** | Ollama (Llama 3.1) |
| **Embeddings** | Nomic Embed Text |
| **Vector Database** | ChromaDB |
| **Document Parsing** | Unstructured |
| **Language** | Python 3.11+ |

## 🚀 Quick Start

### Prerequisites

- **Python 3.11** or higher
- **Ollama** installed locally
- 8GB+ RAM recommended

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/doc_ai.git
   cd doc_ai

2. **Create and activate virtual environment**
    ```bash
    python -m venv venv
    # On Windows:
    venv\Scripts\activate
    # On Mac/Linux:
    source venv/bin/activate

3. **Install dependencies**
    ```bash
    pip install -r requirements.txt

4. **Pull the AI models**
    ```bash
    # Start Ollama service (in background)
    ollama serve
    # Pull the models
    ollama pull llama3.1
    ollama pull nomic-embed-text

5. **Run the application**
    ```bash
    streamlit run app.py