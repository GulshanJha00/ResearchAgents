How we created it:-
First Tools.py
@Tool
uses a tool tag from langchain which helps LLM to use the relevant tool while executing.

web_search Function:-
""" ... """ docstring tells the LLM what your tool does so the agent can decide when to use it.

Function Uses Tavily for real-time websearch based on user query and rank them based on score. It returns title, url, and content

Then on second tool i used BeautifulSoup to extract and removed script, footer, header and extracted text using get_text

agents.py
initialized llm
and called both tools using create_agent. create_agent() is a function provided by LangChain that creates an AI agent capable of reasoning, selecting tools, executing them, and using their results to answer a query.

Writer_promp and all use | lcel to connect all.