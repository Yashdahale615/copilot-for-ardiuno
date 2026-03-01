"""
Rebuild Vector Database with Google Embeddings
Non-interactive version
"""

from rag_engine import build_vector_database

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("🚀 REBUILDING VECTOR DATABASE WITH GOOGLE EMBEDDINGS")
    print("=" * 70)
    
    try:
        build_vector_database()
        
        print("\n" + "=" * 70)
        print("✅ REBUILD COMPLETE!")
        print("=" * 70)
        print("\nVector database rebuilt successfully with Google Gemini embeddings.")
        print("You can now run: streamlit run app.py")
        
    except Exception as e:
        print(f"\n❌ Rebuild failed: {str(e)}")
        print("\nPlease check:")
        print("1. GOOGLE_API_KEY is set in .env file")
        print("2. Dataset folder exists with .txt files")
        print("3. Internet connection is active")
