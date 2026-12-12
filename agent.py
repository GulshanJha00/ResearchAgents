from langchain.agents import create_agent
from tools import web_search, scrape_url
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_mistralai import ChatMistralAI 
import os
from dotenv import load_dotenv
from langchain.agents import create_agent

load_dotenv()

#model setup
llm = ChatMistralAI(
    model="mistral-small-4-0",
    temperature=0,
    api_key=os.getenv("MISTRAL_API_KEY")
)

#1st agent
def built_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search],
    )

#2nd agent
def built_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
    )
