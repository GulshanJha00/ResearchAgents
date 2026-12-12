from agent import built_reader_agent, built_search_agent, writer_chain, critic_chain


def build_research_pipeline(topic: str) -> dict:
    state = {}

    #Step 1
    print("\n"+" ="*50)
    print("Step 1 - Search agent is working ...")
    print(" ="*50)

    search_agent = built_search_agent()
    search_result = search_agent.invoke({
        "messages": [("user",f"Find recent, reliable and detailed information about: {topic}")]
    })
    state['search_result'] = search_result['messages'][-1].content
    print('Search result:- ', state['search_result'])

    #Step 2
    print("\n"+" ="*50)
    print("Step 2 - Reader agent is working ...")
    print(" ="*50)

    reader_agent = built_reader_agent()
    reader_result = reader_agent.invoke({
        "messages": [("user",
        f"Based on the following search results about '{topic}', "
        f"pick the most relevant URL and scrape it for deeper content.\n\n"
        f"Search Results:\n {state['search_result'][:800]}"
        )]
    })
    state['scraped_content'] = reader_result['messages'][-1].content
    print('Reader result:- ', state['scraped_content'])

    #Step 3 - writer chain 
    print("\n"+" ="*50)
    print("Step 3 - Writer is drafting the report ...")
    print(" ="*50)

    research_combined = (
        f"SEARCH RESULTS : \n {state['search_result']} \n\n"
        f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']}"
    )
    state['report'] = writer_chain.invoke({
        "topic":topic,
        "research":research_combined
    })
    print("\n Final Report\n",state['report'])

    #critic report 

    print("\n"+" ="*50)
    print("step 4 - critic is reviewing the report ")
    print("="*50)

    state["feedback"] = critic_chain.invoke({
        "report":state['report']
    })

    print("\n critic report \n", state['feedback'])

    return state


if __name__ == "__main__":
    topic = input("Enter research topic:- ")
    build_research_pipeline(topic)
