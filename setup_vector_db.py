"""
Setup Script - Build Vector Database
Run this ONCE before using the application
"""

from rag_engine import build_vector_database

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("🚀 ARDUINO AI COPILOT - VECTOR DATABASE SETUP")
    print("=" * 70)
    print("\nThis script will:")
    print("1. Load all Arduino datasets from the 'dataset' folder")
    print("2. Create text chunks for efficient retrieval")
    print("3. Generate embeddings using Google Gemini")
    print("4. Build FAISS vector database")
    print("5. Save the database for future use")
    print("\n" + "=" * 70)
    
    input("\nPress ENTER to continue...")
    
    try:
        build_vector_database()
        
        print("\n" + "=" * 70)
        print("✅ SETUP COMPLETE!")
        print("=" * 70)
        print("\nYou can now run the application:")
        print("  streamlit run app.py")
        print("\n" + "=" * 70)
        
    except Exception as e:
        print(f"\n❌ Setup failed: {str(e)}")
        print("\nPlease check:")
        print("1. GOOGLE_API_KEY is set in .env file")
        print("2. Dataset folder exists with .txt files")
        print("3. All dependencies are installed")
