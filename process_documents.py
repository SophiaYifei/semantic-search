"""
Optional script to process documents and create the ChromaDB database.
This can be run separately if you want to process documents programmatically.

Usage:
    python process_documents.py
"""

import os
from pptx import Presentation
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
import chromadb

# Configuration
DATA_FOLDER = "data"
CHROMA_DB_PATH = "chromadb"
COLLECTION_NAME = "course_materials"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
EMBEDDING_MODEL = 'sentence-transformers/all-MiniLM-L6-v2'


def extract_text_from_pptx(file_path):
    """Extract all text from a PowerPoint file."""
    prs = Presentation(file_path)
    texts = []
    for slide_num, slide in enumerate(prs.slides, 1):
        slide_text = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                slide_text.append(shape.text.strip())
        if slide_text:
            texts.append(f"Slide {slide_num}:\n" + "\n".join(slide_text))
    return "\n\n".join(texts)


def extract_text_from_pdf(file_path):
    """Extract all text from a PDF file."""
    reader = PdfReader(file_path)
    texts = []
    for page_num, page in enumerate(reader.pages, 1):
        text = page.extract_text()
        if text.strip():
            texts.append(f"Page {page_num}:\n{text}")
    return "\n\n".join(texts)


def extract_text_from_txt(file_path):
    """Extract text from a plain text file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def load_all_documents(data_folder):
    """Load all documents from the data folder."""
    documents = []
    
    if not os.path.exists(data_folder):
        print(f"Warning: {data_folder} folder not found!")
        return documents
    
    files = os.listdir(data_folder)
    print(f"Found {len(files)} files in {data_folder}")
    
    for filename in files:
        file_path = os.path.join(data_folder, filename)
        
        if filename.startswith('.') or os.path.isdir(file_path):
            continue
        
        try:
            if filename.endswith('.pptx'):
                print(f"  Processing PPTX: {filename}")
                text = extract_text_from_pptx(file_path)
                file_type = 'pptx'
            elif filename.endswith('.pdf'):
                print(f"  Processing PDF: {filename}")
                text = extract_text_from_pdf(file_path)
                file_type = 'pdf'
            elif filename.endswith('.txt'):
                print(f"  Processing TXT: {filename}")
                text = extract_text_from_txt(file_path)
                file_type = 'txt'
            else:
                print(f"  Skipping unsupported file: {filename}")
                continue
            
            if text.strip():
                documents.append({
                    'text': text,
                    'source': filename,
                    'file_type': file_type
                })
                print(f"    ✓ Extracted {len(text)} characters")
            else:
                print(f"    ⚠ No text extracted from {filename}")
                
        except Exception as e:
            print(f"    ✗ Error processing {filename}: {str(e)}")
            continue
    
    print(f"\nSuccessfully loaded {len(documents)} documents")
    return documents


def load_and_process_documents():
    """Main function to load, chunk, embed, and store documents."""
    # Load documents
    raw_documents = load_all_documents(DATA_FOLDER)
    
    if not raw_documents:
        print("No documents found. Please add files to the data/ folder.")
        return
    
    # Chunk documents
    print("\nChunking documents...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    
    chunked_documents = []
    for doc in raw_documents:
        chunks = text_splitter.split_text(doc['text'])
        for i, chunk in enumerate(chunks):
            chunked_documents.append({
                'text': chunk,
                'source': doc['source'],
                'file_type': doc['file_type'],
                'chunk_id': f"{doc['source']}_chunk_{i}",
                'chunk_index': i
            })
    
    print(f"Created {len(chunked_documents)} chunks")
    
    # Generate embeddings
    print("\nGenerating embeddings...")
    model = SentenceTransformer(EMBEDDING_MODEL)
    texts_to_embed = [doc['text'] for doc in chunked_documents]
    embeddings = model.encode(texts_to_embed, show_progress_bar=True)
    
    # Store in ChromaDB
    print("\nStoring in ChromaDB...")
    client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    
    # Delete existing collection if it exists
    try:
        client.delete_collection(COLLECTION_NAME)
        print(f"Deleted existing collection: {COLLECTION_NAME}")
    except:
        pass
    
    collection = client.create_collection(COLLECTION_NAME)
    
    documents = [doc['text'] for doc in chunked_documents]
    ids = [doc['chunk_id'] for doc in chunked_documents]
    metadatas = [
        {
            'source': doc['source'],
            'file_type': doc['file_type'],
            'chunk_index': doc['chunk_index']
        }
        for doc in chunked_documents
    ]
    
    collection.add(
        documents=documents,
        embeddings=embeddings.tolist(),
        ids=ids,
        metadatas=metadatas
    )
    
    print(f"\n✓ Successfully processed and stored {collection.count()} chunks!")
    print(f"  Database location: {CHROMA_DB_PATH}")
    print(f"  Collection name: {COLLECTION_NAME}")


if __name__ == "__main__":
    load_and_process_documents()

