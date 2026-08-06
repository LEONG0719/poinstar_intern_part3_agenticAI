from langchain_core.tools import tool

from retrieval.vector_store import create_vector_store


_retriever = None


def get_retriever():
    global _retriever

    if _retriever is None:
        vectorstore = create_vector_store()
        _retriever = vectorstore.as_retriever()

    return _retriever



@tool
def search_company_document(question:str):
    """
    Search company internal documents
    to answer policy related questions.
    """

    retriever = get_retriever()
    docs = retriever.invoke(question)


    result = "\n\n".join(
        [
            doc.page_content
            for doc in docs
        ]
    )


    return result
