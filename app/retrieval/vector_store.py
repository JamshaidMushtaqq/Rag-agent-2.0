
from langchain_chroma import Chroma

from app.retrieval.embeddings import embeddings


# Connect with existing ChromaDB database
vector_store = Chroma(
    collection_name="rag_agent_documents",
    embedding_function=embeddings,
    persist_directory="./chroma_db"
)


# Add new documents to ChromaDB
def add_documents_to_store(documents):

    if not documents:
        raise ValueError("No documents available to store.")

    ids = vector_store.add_documents(documents)

    print("\nDocuments Stored Successfully!")
    print("New Vectors:", len(ids))
    print("Total Vectors:", vector_store._collection.count())

    return ids
