from tools.document_search import search_company_document



def retrieval_node(state):


    message = state["messages"][-1].content


    result = search_company_document.invoke(
        {
            "question": message
        }
    )


    return {

        "retrieved_context": result

    }
