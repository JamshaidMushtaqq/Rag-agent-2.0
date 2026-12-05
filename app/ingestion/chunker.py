
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path
import uuid


def create_chunks(documents):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )

    chunks = text_splitter.split_documents(documents)

    document_id = str(uuid.uuid4())

    for index, chunk in enumerate(chunks):

        chunk.metadata["document_id"] = document_id
        chunk.metadata["chunk_id"] = index

        source_path = chunk.metadata.get("source", "unknown.pdf")

        chunk.metadata["source"] = Path(source_path).name

    print("\nChunking Completed!")
    print("Total Chunks:", len(chunks))

    return chunks
