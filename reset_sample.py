from app.retrieval.vector_store import vector_store

vector_store._collection.delete(
    where={"source": "sample.pdf"}
)

print("Old sample.pdf vectors deleted!")
print("Remaining vectors:", vector_store._collection.count())