from dotenv import load_dotenv
from langchain.tools import tool
import requests
from tavily import TavilyClient
import os
from bs4 import BeautifulSoup
from rich import print
load_dotenv()
import streamlit as st
import os


tavily_api_key = st.secrets.get(
    "TAVILY_API_KEY",
    os.getenv("TAVILY_API_KEY")
)

if not tavily_api_key:
    raise ValueError("TAVILY_API_KEY is missing")

tavily = TavilyClient(api_key=tavily_api_key)

@tool
def web_search(query:str) -> str:
    """Search the web for recent and reliable information on a topic. Returns Titles, URLs, Snippets."""
    results = tavily.search(query=query,max_results=5)
    out = []
    for r in results['results']:
        out.append(
        f"Title: {r['title']} \nURL: {r['url']} \nSnippet: {r['content'][:300]}\n"
    )
    return "\n____ \n".join(out)

@tool
def scrape_url(url: str) -> str:
    """Scrape and return the clean text from a given URL for deeper reading"""
    try:
        resp = requests.get(url, timeout=8, headers={'User-Agent':"Mozilla/5.0"})
        soup = BeautifulSoup(resp.text,"html.parser")
        for tag in soup(["script","style","nav","footer"]):
            tag.decompose()
        return soup.get_text(separator=" ",strip=True)[:3000]
    except Exception as e:
        return f"Could not scrape URL: {e}"