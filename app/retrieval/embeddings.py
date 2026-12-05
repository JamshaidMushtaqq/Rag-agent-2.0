
from langchain_huggingface import HuggingFaceEmbeddings


# Initialize HuggingFace embedding model
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",

    model_kwargs={
        "device": "cpu"
    },

    encode_kwargs={
        "normalize_embeddings": True
    }
)


def generate_embedding(text):

    # Convert text into numerical vector
    vector = embeddings.embed_query(text)

    print("\nEmbedding Generated Successfully!")

    # Display vector dimensions
    print("Vector Dimensions:", len(vector))

    # Display first 10 values
    print("\nFirst 10 Values:")
    print(vector[:10])

    return vector


if __name__ == "__main__":

    text = "Machine Learning is a branch of Artificial Intelligence."

    generate_embedding(text)
