
from langchain_community.document_loaders import PyPDFLoader
from pathlib import Path


def load_pdf(file_path):

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    loader = PyPDFLoader(str(path))

    documents = loader.load()

    if not documents:
        raise ValueError("PDF contains no readable pages.")

    print("\nPDF Loaded Successfully!")
    print("Total Pages:", len(documents))

    return documents
