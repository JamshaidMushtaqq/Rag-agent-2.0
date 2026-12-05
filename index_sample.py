from app.ingestion.loader import load_pdf
from app.ingestion.chunker import create_chunks
from app.retrieval.vector_store import add_documents_to_store

# Load PDF
documents = load_pdf("data/documents/sample.pdf")

# Create new chunks
chunks = create_chunks(documents)

# Set source name
for chunk in chunks:
    chunk.metadata["source"] = "sample.pdf"

# Store chunks in ChromaDB
ids = add_documents_to_store(chunks)

print("\nPDF Re-indexing Completed!")
print("Total Chunks:", len(chunks))
print("Stored Vectors:", len(ids))