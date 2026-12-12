How we created it:-
First Tools.py
@Tool
uses a tool tag from langchain which helps LLM to use the relevant tool while executing.

web_search Function:-
""" ... """ docstring tells the LLM what your tool does so the agent can decide when to use it.

Function Uses Tavily for real-time websearch based on user query and rank them based on score. It returns title, url, and content
