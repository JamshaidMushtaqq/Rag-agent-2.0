
import os
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from app.retrieval.search import search_documents
from app.generation.llm import llm
from langchain_core.prompts import ChatPromptTemplate


# 1. Define Agent State
class AgentState(TypedDict):
    question: str
    original_question: str
    context: str
    answer: str
    route: str
    relevance: str
    retry_count: int
    sources: list


# 2. Router Node
def route_question(state: AgentState):

    question = state["question"].lower()

    ml_keywords = [
        "machine learning",
        "deep learning",
        "artificial intelligence",
        "supervised learning",
        "unsupervised learning",
        "reinforcement learning",
        "neural network",
        "classification",
        "regression",
        "clustering",
        "training",
        "model evaluation",
        "algorithm",
        "prediction",
        "overfitting",
        "underfitting"
    ]

    if any(keyword in question for keyword in ml_keywords):
        route = "retrieve"
    else:
        route = "out_of_scope"

    print("\nRouter Decision:", route)

    return {"route": route}


# 3. Retrieval Node
def retrieve_documents(state: AgentState):

    documents = search_documents(
        state["question"],
        k=8
    )

    context = "\n\n".join(
        document.page_content for document in documents
    )

    # Extract source information from metadata
    sources = []

    for document in documents:

        metadata = document.metadata

        source_path = metadata.get("source", "Unknown")
        source_name = os.path.basename(source_path)

        page = metadata.get("page")

        # PDF page numbering starts from 0,
        # so add 1 for normal page numbering
        if page is not None:
            page = page + 1

        source_info = {
            "source": source_name,
            "page": page
        }

        if source_info not in sources:
            sources.append(source_info)

    print("\nRetrieved Sources:", sources)

    return {
        "context": context,
        "sources": sources
    }


# 4. Retrieval Grader Node
def grade_documents(state: AgentState):

    prompt = f"""
    You are a document relevance grader.

    Check whether the following context is relevant
    to answering the question.

    Question:
    {state["question"]}

    Context:
    {state["context"]}

    If context is relevant, return only YES.
    If context is not relevant, return only NO.
    """

    response = llm.invoke(prompt)

    decision = response.content.strip().upper()

    if decision.startswith("YES"):
        relevance = "relevant"
    else:
        relevance = "irrelevant"

    print("\nDocument Relevance:", relevance)

    return {
        "relevance": relevance
    }


# 5. Query Rewriting Node
def rewrite_question(state: AgentState):

    prompt = f"""
    You are a query optimization assistant.

    Rewrite the user's question to make document
    retrieval more effective.

    Keep the original meaning unchanged.
    Use clear and specific words.

    Original Question:
    {state["question"]}

    Return only the rewritten question.
    """

    response = llm.invoke(prompt)

    rewritten_question = response.content.strip()

    print("\nOriginal Question:", state["question"])
    print("\nRewritten Question:", rewritten_question)

    return {
        "question": rewritten_question,
        "retry_count": state["retry_count"] + 1
    }


# 6. Decide Next Node
def decide_after_grading(state: AgentState):

    if state["relevance"] == "relevant":
        return "generate"

    if state["retry_count"] < 2:
        return "rewrite"

    return "out_of_scope"


# 7. Generation Node
def generate_answer(state: AgentState):

    prompt = ChatPromptTemplate.from_template("""
    Answer using ONLY the provided context.

    If information is missing, say:
    I could not find this information in the provided document.

    Context:
    {context}

    Question:
    {question}

    Answer:
    """)

    formatted_prompt = prompt.format(
        context=state["context"],
        question=state["original_question"]
    )

    response = llm.invoke(formatted_prompt)

    return {
        "answer": response.content
    }


# 8. Out of Scope Node
def handle_out_of_scope(state: AgentState):

    return {
        "answer": "Sorry, this question is outside the scope of my Machine Learning document.",
        "sources": []
    }


# 9. Conditional Routing Function
def decide_next_node(state: AgentState):

    return state["route"]


# 10. Build Graph
graph_builder = StateGraph(AgentState)

graph_builder.add_node("router", route_question)
graph_builder.add_node("retrieve", retrieve_documents)
graph_builder.add_node("grader", grade_documents)
graph_builder.add_node("rewrite", rewrite_question)
graph_builder.add_node("generate", generate_answer)
graph_builder.add_node("out_of_scope", handle_out_of_scope)


# 11. Connect Nodes

graph_builder.add_edge(START, "router")

graph_builder.add_conditional_edges(
    "router",
    decide_next_node,
    {
        "retrieve": "retrieve",
        "out_of_scope": "out_of_scope"
    }
)

graph_builder.add_edge("retrieve", "grader")

graph_builder.add_conditional_edges(
    "grader",
    decide_after_grading,
    {
        "generate": "generate",
        "rewrite": "rewrite",
        "out_of_scope": "out_of_scope"
    }
)

graph_builder.add_edge("rewrite", "retrieve")

graph_builder.add_edge("generate", END)
graph_builder.add_edge("out_of_scope", END)


# 12. Compile Graph
rag_agent = graph_builder.compile()


# 13. Run Agent
def ask_agent(question):

    result = rag_agent.invoke({

        "question": question,
        "original_question": question,
        "context": "",
        "answer": "",
        "route": "",
        "relevance": "",
        "retry_count": 0,
        "sources": []

    })

    return {
        "answer": result["answer"],
        "sources": result.get("sources", [])
    }


# 14. Test
if __name__ == "__main__":

    question = "What is Machine Learning?"

    result = ask_agent(question)

    print("\nFinal Agent Answer:")
    print(result["answer"])

    print("\nSource Citations:")
    for source in result["sources"]:
        print(
            f"PDF: {source['source']} | Page: {source['page']}"
        )
