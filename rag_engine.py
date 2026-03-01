"""
RAG Engine with LangChain for Arduino Knowledge Base
Implements Retrieval-Augmented Generation
"""

import os
from typing import List
from dotenv import load_dotenv
import hashlib
import numpy as np

# LangChain imports - avoid text_splitters that import transformers
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_community.vectorstores import FAISS

load_dotenv()


class SimpleTextSplitter:
    """Simple text splitter that doesn't require transformers"""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50, separator: str = "\n"):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separator = separator
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into chunks"""
        chunks = []
        for doc in documents:
            text = doc.page_content
            metadata = doc.metadata
            
            # Split by separator
            parts = text.split(self.separator)
            
            current_chunk = ""
            for part in parts:
                if len(current_chunk) + len(part) + len(self.separator) <= self.chunk_size:
                    current_chunk += part + self.separator
                else:
                    if current_chunk:
                        chunks.append(Document(page_content=current_chunk.strip(), metadata=metadata))
                    current_chunk = part + self.separator
            
            if current_chunk:
                chunks.append(Document(page_content=current_chunk.strip(), metadata=metadata))
        
        return chunks


class SimpleEmbeddings(Embeddings):
    """Simple hash-based embeddings that don't require external dependencies"""
    
    def __init__(self, dimensions: int = 384):
        self.dimensions = dimensions
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed a list of documents"""
        return [self._embed_text(text) for text in texts]
    
    def embed_query(self, text: str) -> List[float]:
        """Embed a query"""
        return self._embed_text(text)
    
    def _embed_text(self, text: str) -> List[float]:
        """Create a simple embedding from text using character-level features"""
        # Normalize text
        text = text.lower().strip()
        
        # Create a deterministic vector based on text features
        vector = np.zeros(self.dimensions)
        
        # Use multiple hash functions for better distribution
        for i in range(self.dimensions // 4):
            # Hash with different seeds
            hash1 = int(hashlib.md5((text + str(i)).encode()).hexdigest(), 16)
            hash2 = int(hashlib.sha1((text + str(i*2)).encode()).hexdigest(), 16)
            hash3 = int(hashlib.sha256((text + str(i*3)).encode()).hexdigest(), 16)
            hash4 = int(hashlib.blake2b((text + str(i*4)).encode()).hexdigest(), 16)
            
            vector[i*4] = (hash1 % 1000) / 1000.0
            vector[i*4 + 1] = (hash2 % 1000) / 1000.0
            vector[i*4 + 2] = (hash3 % 1000) / 1000.0
            vector[i*4 + 3] = (hash4 % 1000) / 1000.0
        
        # Add character frequency features
        char_freq = {}
        for char in text:
            char_freq[char] = char_freq.get(char, 0) + 1
        
        # Normalize by text length
        if len(text) > 0:
            for i, char in enumerate(sorted(char_freq.keys())[:50]):
                if i < len(vector):
                    vector[i] += char_freq[char] / len(text)
        
        # Add word-level features
        words = text.split()
        for i, word in enumerate(words[:20]):
            if i < len(vector):
                word_hash = int(hashlib.md5(word.encode()).hexdigest(), 16)
                vector[i] += (word_hash % 100) / 100.0
        
        # Normalize vector
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        
        return vector.tolist()


class ArduinoRAG:
    """RAG system for Arduino code generation"""
    
    def __init__(self, dataset_path: str = "dataset"):
        self.dataset_path = dataset_path
        self.vector_store = None
        
        # Initialize simple embeddings (no external dependencies)
        print("🔧 Initializing embeddings model...")
        self.embeddings = SimpleEmbeddings(dimensions=384)
        print("✅ Embeddings model ready!")
    
    def load_documents(self) -> List[Document]:
        """Load all documents from dataset directory"""
        print("📚 Loading Arduino dataset...")
        documents = []
        
        # Load all .txt files from dataset directory
        if os.path.exists(self.dataset_path):
            for filename in os.listdir(self.dataset_path):
                if filename.endswith('.txt'):
                    filepath = os.path.join(self.dataset_path, filename)
                    try:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            content = f.read()
                            doc = Document(
                                page_content=content,
                                metadata={"source": filepath}
                            )
                            documents.append(doc)
                        print(f"  ✅ Loaded: {filename}")
                    except Exception as e:
                        print(f"  ⚠️ Error loading {filename}: {e}")
        
        print(f"✅ Total documents loaded: {len(documents)}")
        return documents
    
    def create_vector_store(self, documents: List[Document]):
        """Create FAISS vector store from documents"""
        print("\n🧠 Creating vector database...")
        
        # Split documents into chunks using simple splitter
        text_splitter = SimpleTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separator="\n"
        )
        chunks = text_splitter.split_documents(documents)
        print(f"  📄 Created {len(chunks)} text chunks")
        
        # Create vector store
        print("  🔄 Generating embeddings...")
        self.vector_store = FAISS.from_documents(chunks, self.embeddings)
        print("  ✅ Vector database created!")
        
        return self.vector_store
    
    def save_vector_store(self, path: str = "arduino_vector_db"):
        """Save vector store to disk"""
        if self.vector_store:
            print(f"\n💾 Saving vector database to {path}...")
            self.vector_store.save_local(path)
            print("  ✅ Vector database saved!")
    
    def load_vector_store(self, path: str = "arduino_vector_db"):
        """Load vector store from disk"""
        if os.path.exists(path):
            print(f"📂 Loading vector database from {path}...")
            self.vector_store = FAISS.load_local(
                path,
                self.embeddings,
                allow_dangerous_deserialization=True
            )
            print("  ✅ Vector database loaded!")
            return self.vector_store
        else:
            print(f"  ⚠️ Vector database not found at {path}")
            return None
    
    def retrieve_relevant_docs(self, query: str, k: int = 4) -> List[Document]:
        """Retrieve relevant documents for a query"""
        if not self.vector_store:
            raise ValueError("Vector store not initialized. Please load or create it first.")
        
        # Perform similarity search
        docs = self.vector_store.similarity_search(query, k=k)
        return docs
    
    def get_context(self, query: str, k: int = 4) -> str:
        """Get context string from relevant documents"""
        docs = self.retrieve_relevant_docs(query, k=k)
        context = "\n\n".join([doc.page_content for doc in docs])
        return context


def build_vector_database():
    """Build and save vector database (run once)"""
    print("=" * 60)
    print("🚀 Arduino RAG - Building Vector Database")
    print("=" * 60)
    
    # Initialize RAG
    rag = ArduinoRAG()
    
    # Load documents
    documents = rag.load_documents()
    
    if not documents:
        print("❌ No documents found! Please check dataset directory.")
        return
    
    # Create vector store
    rag.create_vector_store(documents)
    
    # Save vector store
    rag.save_vector_store()
    
    print("\n" + "=" * 60)
    print("✅ Vector Database Build Complete!")
    print("=" * 60)


if __name__ == "__main__":
    # Build vector database when run directly
    build_vector_database()
