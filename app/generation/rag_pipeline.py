
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from app.retrieval.search import search_documents


# Initialize local LLM
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0
)


# Create Prompt Template
prompt = ChatPromptTemplate.from_template("""
You are a helpful AI assistant.

Answer the question using ONLY the context provided below.

If the answer is not present in the context, say:
"I could not find this information in the provided document."

Context:
{context}

Question:
{question}

Answer:
""")


def ask_rag(question):

    # Step 1: Retrieve relevant documents
    documents = search_documents(question, k=3)

    # Step 2: Combine retrieved chunks
    context = "\n\n".join(
        document.page_content for document in documents
    )

    # Step 3: Create prompt
    formatted_prompt = prompt.format(
        context=context,
        question=question
    )

    # Step 4: Generate answer
    response = llm.invoke(formatted_prompt)

    return response.content


if __name__ == "__main__":

    question = "What is the capital of Pakistan?"

    answer = ask_rag(question)

    print("\nRAG Answer:")
    print(answer)
