
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from rank_bm25 import BM25Okapi

from app.retrieval.embeddings import embeddings


# Connect to ChromaDB
vector_store = Chroma(
    collection_name="rag_agent_documents",
    embedding_function=embeddings,
    persist_directory="./chroma_db"
)


# Retrieve all stored documents for BM25
def get_all_documents():

    data = vector_store.get()

    documents = []

    for index, content in enumerate(data["documents"]):

        from langchain_core.documents import Document

        metadata = data["metadatas"][index] if data["metadatas"] else {}

        documents.append(
            Document(
                page_content=content,
                metadata=metadata or {}
            )
        )

    return documents


# Semantic Search
def semantic_search(query, k=5):

    return vector_store.similarity_search(
        query,
        k=k * 3
    )


# Keyword Search using BM25
def keyword_search(query, k=5):

    documents = get_all_documents()

    if not documents:
        return []

    tokenized_documents = [
        document.page_content.lower().split()
        for document in documents
    ]

    tokenized_query = query.lower().split()

    bm25 = BM25Okapi(tokenized_documents)

    scores = bm25.get_scores(tokenized_query)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True
    )

    results = []

    for index in ranked_indices:

        if scores[index] <= 0:
            continue

        results.append(documents[index])

        if len(results) == k * 3:
            break

    return results


# Reciprocal Rank Fusion
def reciprocal_rank_fusion(
    semantic_results,
    keyword_results,
    k=5
):

    scores = {}
    documents = {}

    rank_constant = 60

    result_lists = [
        semantic_results,
        keyword_results
    ]

    for result_list in result_lists:

        for rank, document in enumerate(result_list):

            unique_id = (
                document.metadata.get("source", ""),
                document.metadata.get("page", ""),
                document.page_content.strip()
            )

            scores[unique_id] = scores.get(unique_id, 0) + (
                1 / (rank_constant + rank + 1)
            )

            documents[unique_id] = document

    ranked_documents = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    return [
        documents[unique_id]
        for unique_id in ranked_documents[:k]
    ]


# Hybrid Search
def search_documents(query, k=5):

    semantic_results = semantic_search(query, k)

    keyword_results = keyword_search(query, k)

    final_results = reciprocal_rank_fusion(
        semantic_results,
        keyword_results,
        k
    )

    print("\nSearch Query:", query)

    print(
        "\nSemantic Results:",
        len(semantic_results)
    )

    print(
        "Keyword Results:",
        len(keyword_results)
    )

    print(
        "Hybrid Results:",
        len(final_results)
    )

    for index, document in enumerate(final_results):

        print(f"\n------ Result {index + 1} ------")

        print("\nContent:")
        print(document.page_content)

        print("\nMetadata:")
        print(document.metadata)

    return final_results


if __name__ == "__main__":

    question = "Explain the standard machine learning lifecycle."

    search_documents(question, k=5)
