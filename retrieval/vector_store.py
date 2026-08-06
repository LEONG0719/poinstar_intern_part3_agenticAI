from langchain_community.document_loaders import TextLoader

from langchain_community.embeddings import HuggingFaceEmbeddings

from langchain_community.vectorstores import Chroma



def create_vector_store():

    loader = TextLoader(
        "documents/company_policy.txt"
    )


    documents = loader.load()


    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )


    vectorstore = Chroma.from_documents(
        documents,
        embeddings,
        persist_directory="vectorstore"
    )


    return vectorstore