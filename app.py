"""
Semantic Search Engine for Course Materials
AIPI 510: Data Sourcing for Analytics - Week 13

This app allows users to search through course materials (PPTX, PDF, TXT files)
using natural language queries with semantic search capabilities.
"""

import chromadb
from sentence_transformers import SentenceTransformer
import streamlit as st

# Configuration
CHROMA_DB_PATH = "chromadb"
COLLECTION_NAME = "course_materials"
EMBEDDING_MODEL = 'sentence-transformers/all-MiniLM-L6-v2'

# Page configuration
st.set_page_config(
    page_title="Course Materials Semantic Search",
    page_icon="🔍",
    layout="wide"
)

# Cache the embedding model (loads once and reuses)
@st.cache_resource
def load_model():
    """Load and cache the embedding model."""
    with st.spinner("Loading embedding model..."):
        model = SentenceTransformer(EMBEDDING_MODEL)
    return model

# Cache the ChromaDB collection (loads once and reuses)
@st.cache_resource
def load_collection():
    """Load and cache the ChromaDB collection."""
    try:
        client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        collection = client.get_collection(COLLECTION_NAME)
        return collection, None
    except Exception as e:
        return None, str(e)

# Load model and collection
model = load_model()
collection, collection_error = load_collection()

# Main UI
st.title("🔍 Course Materials Semantic Search")
st.markdown("Search through your course materials using natural language. Ask questions like 'What is causal inference?' or 'Explain power analysis'")

# Display database status
if collection_error:
    st.error(f"⚠️ Error loading database: {collection_error}")
    st.info("Please run the notebook first to process your documents and create the database.")
elif collection:
    st.success(f"✓ Database loaded successfully! ({collection.count()} documents indexed)")
else:
    st.warning("⚠️ Database not found. Please process documents first.")

# Search interface
st.divider()

# Example queries
example_queries = [
    "What is machine learning?",
    "How do I perform power analysis?",
    "What are the key concepts in causal inference?",
    "Explain project requirements"
]

# Create columns for layout
col1, col2 = st.columns([3, 1])

with col1:
    query = st.text_input(
        "Search Query",
        placeholder="Enter your question about course materials...",
        label_visibility="collapsed"
    )

with col2:
    n_results = st.number_input(
        "Results",
        min_value=1,
        max_value=10,
        value=5,
        help="Number of results to return"
    )

# Example queries buttons
st.markdown("**Try these examples:**")
example_cols = st.columns(4)
for i, example in enumerate(example_queries):
    with example_cols[i]:
        if st.button(example, key=f"example_{i}", use_container_width=True):
            query = example
            st.rerun()

# Search function
def semantic_search(query, n_results=5):
    """
    Perform semantic search over the course materials.
    
    Args:
        query: Search query string
        n_results: Number of results to return
    
    Returns:
        List of results with metadata
    """
    if not collection:
        return None, "Database is empty. Please run the notebook to process your documents first."
    
    if collection.count() == 0:
        return None, "Database is empty. Please run the notebook to process your documents first."
    
    # Convert query to embedding
    query_embedding = model.encode([query])
    
    # Search in ChromaDB
    results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=n_results
    )
    
    # Format results
    if not results['documents'] or len(results['documents'][0]) == 0:
        return None, "No results found. Try rephrasing your query."
    
    formatted_results = []
    for i, (doc, metadata) in enumerate(zip(results['documents'][0], results['metadatas'][0]), 1):
        formatted_results.append({
            'rank': i,
            'source': metadata.get('source', 'Unknown'),
            'file_type': metadata.get('file_type', 'Unknown'),
            'chunk_index': metadata.get('chunk_index', '?'),
            'content': doc
        })
    
    return formatted_results, None

# Perform search when query is entered
if query:
    st.divider()
    
    with st.spinner("Searching..."):
        results, error = semantic_search(query, n_results)
    
    if error:
        st.warning(error)
    elif results:
        st.subheader(f"📄 Search Results for: '{query}'")
        st.markdown(f"Found {len(results)} result(s)")
        
        # Display results
        for result in results:
            with st.expander(
                f"Result {result['rank']} | 📁 {result['source']} ({result['file_type'].upper()}) | Chunk #{result['chunk_index']}",
                expanded=(result['rank'] == 1)  # Expand first result by default
            ):
                st.markdown(f"**Source:** `{result['source']}` | **Type:** `{result['file_type']}` | **Chunk:** `#{result['chunk_index']}`")
                st.markdown("---")
                st.markdown(result['content'])

# Sidebar with information
with st.sidebar:
    st.header("ℹ️ About")
    st.markdown("""
    This semantic search engine uses:
    - **Embedding Model:** SentenceTransformer (all-MiniLM-L6-v2)
    - **Vector Database:** ChromaDB
    - **Search Method:** Cosine similarity
    
    Search understands meaning, not just keywords!
    """)
    
    if collection:
        st.metric("Documents Indexed", collection.count())
    
    st.divider()
    st.markdown("""
    **How it works:**
    1. Documents are split into chunks
    2. Each chunk is converted to a vector
    3. Your query is also converted to a vector
    4. Similar vectors are found using cosine similarity
    """)
