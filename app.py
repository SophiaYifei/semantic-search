"""
Semantic Search Engine for Course Materials
AIPI 510: Data Sourcing for Analytics - Week 13

This app allows users to search through course materials (PPTX, PDF, TXT files)
using natural language queries with semantic search capabilities.
"""

import os
import chromadb
from sentence_transformers import SentenceTransformer
import gradio as gr

# Configuration
CHROMA_DB_PATH = "chromadb"
COLLECTION_NAME = "course_materials"
EMBEDDING_MODEL = 'sentence-transformers/all-MiniLM-L6-v2'

# Initialize embedding model
print("Loading embedding model...")
model = SentenceTransformer(EMBEDDING_MODEL)
print("Model loaded successfully!")

# Initialize ChromaDB client
print(f"Connecting to ChromaDB at {CHROMA_DB_PATH}...")
client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

# Get or create collection
try:
    collection = client.get_collection(COLLECTION_NAME)
    print(f"✓ Loaded existing collection: {COLLECTION_NAME}")
    print(f"  Total documents in database: {collection.count()}")
except:
    print(f"⚠ Collection '{COLLECTION_NAME}' not found!")
    print("  Please run the notebook first to process your documents and create the database.")
    print("  Or uncomment the code below to process files on-the-fly (slow).")
    
    # If you want to process files automatically (uncomment if needed):
    # from process_documents import load_and_process_documents
    # load_and_process_documents()
    # collection = client.get_collection(COLLECTION_NAME)
    
    # For now, create empty collection to prevent errors
    collection = client.create_collection(COLLECTION_NAME)
    print(f"  Created empty collection. Please process documents first.")


def semantic_search(query, n_results=5):
    """
    Perform semantic search over the course materials.
    
    Args:
        query: Search query string
        n_results: Number of results to return
    
    Returns:
        Formatted string with search results including source information
    """
    if collection.count() == 0:
        return "⚠ Database is empty. Please run the notebook to process your documents first."
    
    # Convert query to embedding
    query_embedding = model.encode([query])
    
    # Search in ChromaDB
    # ChromaDB uses cosine similarity by default to find similar vectors
    results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=n_results
    )
    
    # Format results
    if not results['documents'] or len(results['documents'][0]) == 0:
        return "No results found. Try rephrasing your query."
    
    output_lines = []
    for i, (doc, metadata) in enumerate(zip(results['documents'][0], results['metadatas'][0]), 1):
        source = metadata.get('source', 'Unknown')
        file_type = metadata.get('file_type', 'Unknown')
        chunk_idx = metadata.get('chunk_index', '?')
        
        output_lines.append(f"\n{'='*80}")
        output_lines.append(f"Result {i} | Source: {source} ({file_type.upper()}) | Chunk #{chunk_idx}")
        output_lines.append(f"{'='*80}")
        output_lines.append(doc)
        output_lines.append("")
    
    return "\n".join(output_lines)


# Create Gradio interface
demo = gr.Interface(
    fn=semantic_search,
    inputs=gr.Textbox(
        label="Search Query",
        placeholder="Enter your question about course materials...",
        lines=2
    ),
    outputs=gr.Textbox(
        label="Search Results",
        lines=15
    ),
    title="Modeling Course Materials Semantic Search",
    description="Search through your course materials using natural language. Ask questions like 'What is causal inference?' or 'Explain power analysis'",
    examples=[
        "What is machine learning?",
        "How do I perform power analysis?",
        "What are the key concepts in causal inference?",
        "Explain project requirements"
    ]
)

if __name__ == "__main__":
    demo.launch()

