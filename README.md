# AIPI 510 Course Materials Semantic Search Engine

A semantic search engine that allows you to search through course materials (PPTX, PDF, and TXT files) using natural language queries. Built for AIPI 510: Data Sourcing for Analytics.

## 🎯 Features

- **Multi-format Support**: Processes PowerPoint (PPTX), PDF, and text files
- **Semantic Search**: Understands meaning, not just keywords
- **Smart Chunking**: Intelligently splits documents to find precise results
- **Persistent Storage**: Vector database saves processing time
- **Interactive UI**: Easy-to-use Gradio web interface

## 🚀 Quick Start

### Local Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Process your documents** (first time only):
   - Open `semantic_search_starter_notebook.ipynb`
   - Run all cells to process files in the `data/` folder
   - This creates the vector database in `chromadb/`

3. **Run the app**:
   ```bash
   python app.py
   ```

4. **Access the interface**:
   - Open the URL shown in terminal (usually `http://127.0.0.1:7860`)

### Deployment to Hugging Face Spaces

1. **Create a Hugging Face account** and create a new Space

2. **Upload your files**:
   ```
   semantic_search/
   ├── app.py
   ├── requirements.txt
   ├── README.md
   ├── chromadb/          (upload the entire folder)
   └── data/              (optional, if you want to reprocess)
   ```

3. **Configure Space settings**:
   - SDK: Gradio
   - Python version: 3.10+

4. **Push to Hugging Face**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME
   git push -u origin main
   ```

## 📁 Project Structure

```
semantic_search/
├── app.py                          # Main application file
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── semantic_search_starter_notebook.ipynb  # Processing notebook
├── chromadb/                       # Vector database (auto-generated)
│   └── chroma.sqlite3
└── data/                           # Your course materials
    ├── W1.pptx
    ├── W2.pptx
    ├── Knowledge Check_final.pdf
    └── ...
```

## 🔍 How It Works

1. **Document Processing**: 
   - Extracts text from PPTX, PDF, and TXT files
   - Splits long documents into smaller chunks (1000 chars, 200 char overlap)
   - Preserves metadata (source file, file type, chunk index)

2. **Vectorization**:
   - Converts text chunks to numerical vectors (embeddings) using SentenceTransformer
   - Similar texts have similar vectors in high-dimensional space

3. **Storage**:
   - Stores vectors in ChromaDB (persistent vector database)
   - Enables fast similarity search

4. **Search**:
   - Converts user query to embedding
   - Finds most similar chunks using cosine similarity
   - Returns formatted results with source information

## 💡 Example Queries

- "What is machine learning?"
- "How do I perform power analysis?"
- "Explain causal inference concepts"
- "What are the project requirements?"
- "Tell me about regression analysis"

## 🛠️ Technical Details

- **Embedding Model**: `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions)
- **Chunking Strategy**: RecursiveCharacterTextSplitter (1000 chars, 200 overlap)
- **Vector Database**: ChromaDB (persistent storage)
- **Similarity Metric**: Cosine similarity
- **UI Framework**: Gradio

## 📝 Notes

- First-time processing may take several minutes depending on file sizes
- The vector database (`chromadb/`) persists between sessions
- To rebuild the database, delete the `chromadb/` folder and rerun the notebook
- Supported file formats: `.pptx`, `.pdf`, `.txt`

## 🐛 Troubleshooting

**Issue**: "Collection not found" error
- **Solution**: Run the notebook first to process documents and create the database

**Issue**: No results found
- **Solution**: Try rephrasing your query or check if documents were processed correctly

**Issue**: Slow processing
- **Solution**: This is normal for first-time processing. Subsequent searches are fast.

## 📚 Dependencies

- `chromadb`: Vector database
- `gradio`: Web interface
- `sentence-transformers`: Embedding model
- `python-pptx`: PowerPoint file processing
- `pypdf`: PDF file processing
- `langchain`: Text splitting utilities

## 👤 Author

Built for AIPI 510: Data Sourcing for Analytics - Week 13

## 📄 License

This project is for educational purposes.

