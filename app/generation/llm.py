
import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_groq import ChatGroq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if GROQ_API_KEY:
    print("Using Groq Cloud LLM")

    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        api_key=GROQ_API_KEY
    )

else:
    print("Using Local Ollama LLM")

    llm = ChatOllama(
        model="llama3.2:3b",
        temperature=0
    )


def generate_response(question):
    response = llm.invoke(question)
    return response.content
