"""
Doc_AI - Multi-Format Document Q&A System
Main Application Entry Point
"""

import streamlit as st
import os
import shutil
from pathlib import Path
from src.utils.file_handlers import DocumentProcessor
from src.utils.helpers import get_file_hash, format_file_size, chunk_text
from src.core.ollama_client import OllamaClient
from src.core.vector_store import VectorStore

# Page configuration
st.set_page_config(
    page_title="Doc_AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'documents_processed' not in st.session_state:
    st.session_state.documents_processed = False
if 'ollama_client' not in st.session_state:
    st.session_state.ollama_client = OllamaClient()
if 'vector_store' not in st.session_state:
    st.session_state.vector_store = VectorStore()
if 'document_chunks' not in st.session_state:
    st.session_state.document_chunks = []
if 'uploaded_file_names' not in st.session_state:
    st.session_state.uploaded_file_names = []
if 'file_uploader_key' not in st.session_state:
    st.session_state.file_uploader_key = 0
if 'processing' not in st.session_state:
    st.session_state.processing = False

def reset_file_uploader():
    """Reset the file uploader by incrementing the key"""
    st.session_state.file_uploader_key += 1

def main():
    """Main application entry point"""
    
    # Header
    st.title("🧠 Doc_AI")
    st.subheader("Chat with your documents")
    st.markdown("---")
    
    # Check Ollama connection
    if not st.session_state.ollama_client.test_connection():
        st.error("⚠️ Ollama is not running! Please start Ollama with `ollama serve`")
        return
    
    # Sidebar
    with st.sidebar:
        st.header("📁 Document Upload")
        st.info("Upload your documents and start asking questions!")
        
        # File uploader with dynamic key
        uploaded_files = st.file_uploader(
            "Choose files",
            type=['pdf', 'docx', 'pptx', 'xlsx', 'csv', 'txt'],
            accept_multiple_files=True,
            key=f"file_uploader_{st.session_state.file_uploader_key}"
        )
        
        if uploaded_files:
            st.session_state.uploaded_file_names = [f.name for f in uploaded_files]
            st.success(f"✅ {len(uploaded_files)} file(s) uploaded")
            st.caption("Files will be processed when you click 'Process Documents'")
            
            if st.button("🚀 Process Documents", type="primary"):
                with st.spinner("Processing documents... This may take a few moments."):
                    process_documents(uploaded_files)
                st.session_state.documents_processed = True
                st.success("✅ Documents processed successfully!")
                st.rerun()
        
        # File Management Section
        st.divider()
        st.subheader("📂 File Management")
        
        uploads_dir = "data/uploads"
        if os.path.exists(uploads_dir):
            files = [f for f in os.listdir(uploads_dir) if os.path.isfile(os.path.join(uploads_dir, f))]
            
            if files:
                st.caption(f"📄 {len(files)} file(s) stored")
                for file in files:
                    file_path = os.path.join(uploads_dir, file)
                    size = os.path.getsize(file_path)
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.caption(f"📄 {file} ({format_file_size(size)})")
                    with col2:
                        if st.button(f"🗑️", key=f"del_{file}"):
                            try:
                                os.remove(file_path)
                                if file in st.session_state.uploaded_file_names:
                                    st.session_state.uploaded_file_names.remove(file)
                                remaining_files = [f for f in os.listdir(uploads_dir) if os.path.isfile(os.path.join(uploads_dir, f))]
                                if not remaining_files:
                                    st.session_state.documents_processed = False
                                    st.session_state.document_chunks = []
                                    st.session_state.messages = []
                                    st.session_state.vector_store.clear()
                                    reset_file_uploader()
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error deleting {file}: {e}")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("🗑️ Delete All Files", type="secondary"):
                        try:
                            for f in files:
                                os.remove(os.path.join(uploads_dir, f))
                            st.session_state.uploaded_file_names = []
                            st.session_state.documents_processed = False
                            st.session_state.vector_store.clear()
                            st.session_state.document_chunks = []
                            st.session_state.messages = []
                            reset_file_uploader()
                            st.success("✅ All files deleted!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error deleting files: {e}")
                
                with col2:
                    if st.button("🧹 Clear Vector Store", help="Remove embeddings but keep files"):
                        st.session_state.vector_store.clear()
                        st.session_state.document_chunks = []
                        st.session_state.documents_processed = False
                        st.session_state.messages = []
                        st.success("✅ Vector store cleared!")
                        st.rerun()
            else:
                st.caption("No files in storage")
        
        if st.session_state.documents_processed:
            st.divider()
            st.metric("📚 Document Chunks", len(st.session_state.document_chunks))
            
            if st.button("🗑️ Clear Documents", type="secondary"):
                try:
                    st.session_state.vector_store.clear()
                    st.session_state.document_chunks = []
                    st.session_state.documents_processed = False
                    st.session_state.messages = []
                    st.session_state.uploaded_file_names = []
                    
                    if os.path.exists(uploads_dir):
                        shutil.rmtree(uploads_dir)
                        os.makedirs(uploads_dir, exist_ok=True)
                    
                    reset_file_uploader()
                    st.success("✅ All documents cleared!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error clearing documents: {e}")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 💬 Chat with your documents")
        
        if not st.session_state.documents_processed:
            st.info("👈 Upload documents in the sidebar to get started!")
        else:
            st.success(f"✅ Chat with your documents! You can ask questions about the uploaded files.")
        
        # DYNAMIC CHAT - No fixed height container
        # Display all messages in order
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])
        
        # Show thinking indicator if processing
        if st.session_state.processing:
            with st.chat_message("assistant"):
                st.write("⏳ Thinking...")
        
        # Chat input - DYNAMIC, moves with content
        prompt = st.chat_input("Ask a question about your documents...", disabled=st.session_state.processing)

        if prompt and not st.session_state.processing:
            # Set processing flag
            st.session_state.processing = True
            
            # Add user message IMMEDIATELY
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            # Use spinner for loading animation
            with st.spinner("🧠 Thinking... Please wait..."):
                # Generate response
                if st.session_state.documents_processed and st.session_state.document_chunks:
                    relevant_chunks = st.session_state.vector_store.search(prompt, n_results=5)
                    context_texts = [chunk['text'] for chunk in relevant_chunks if chunk.get('text')]
                    
                    if context_texts:
                        response = st.session_state.ollama_client.generate_response_with_context(
                            prompt, 
                            context_texts
                        )
                    else:
                        response = "No relevant document chunks found. Please try a different question."
                else:
                    response = st.session_state.ollama_client.generate_response(prompt)
            
            # Add assistant message
            st.session_state.messages.append({"role": "assistant", "content": response})
            
            # Clear processing flag
            st.session_state.processing = False
            st.rerun()
    
    with col2:
        st.markdown("### 📊 Document Status")
        if st.session_state.documents_processed:
            st.success("✅ Documents processed and ready")
            st.caption(f"💬 {len(st.session_state.messages)} messages in chat")
            st.caption(f"📄 {len(st.session_state.document_chunks)} chunks in vector store")
        else:
            st.caption("No documents processed yet")
        st.caption("Supported formats: PDF, DOCX, PPTX, XLSX, CSV, TXT")

def process_documents(uploaded_files):
    """Process uploaded documents and prepare for Q&A"""
    
    st.session_state.vector_store.clear()
    all_chunks = []
    
    os.makedirs("data/uploads", exist_ok=True)
    
    progress_bar = st.sidebar.progress(0)
    status_text = st.sidebar.empty()
    
    total_files = len(uploaded_files)
    
    for idx, uploaded_file in enumerate(uploaded_files):
        status_text.text(f"Processing: {uploaded_file.name}")
        
        file_path = os.path.join("data/uploads", uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        try:
            text = DocumentProcessor.process_file(file_path)
            if text:
                chunks = chunk_text(text, chunk_size=1000, overlap=200)
                
                for i, chunk in enumerate(chunks):
                    all_chunks.append({
                        'text': chunk,
                        'metadata': {
                            'source': uploaded_file.name,
                            'chunk_index': i,
                            'total_chunks': len(chunks)
                        }
                    })
                st.sidebar.success(f"✅ Processed: {uploaded_file.name} ({len(chunks)} chunks)")
            else:
                st.sidebar.warning(f"⚠️ No text from: {uploaded_file.name}")
        except Exception as e:
            st.sidebar.error(f"❌ Error processing {uploaded_file.name}: {str(e)}")
        
        progress_bar.progress((idx + 1) / total_files)
    
    if all_chunks:
        chunk_texts = [chunk['text'] for chunk in all_chunks]
        chunk_metadatas = [chunk['metadata'] for chunk in all_chunks]
        
        status_text.text("🧠 Generating embeddings...")
        st.session_state.vector_store.add_documents(chunk_texts, chunk_metadatas)
        st.session_state.document_chunks = chunk_texts
        
        status_text.text(f"✅ Added {len(all_chunks)} chunks to vector store!")
    else:
        status_text.text("❌ No text could be extracted.")
    
    progress_bar.empty()
    status_text.empty()

if __name__ == "__main__":
    main()