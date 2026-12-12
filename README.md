# Multi-Agent Research System

**Live application:** https://researchagents.streamlit.app

An AI-powered research assistant that takes a topic, searches the web for relevant information, reads selected sources, writes a structured research report, and evaluates that report with a critic chain.

The project demonstrates how multiple AI agents and LLM chains can be combined into a sequential research workflow using Python, LangChain, Groq, Tavily, BeautifulSoup, and Streamlit.

---

## Table of Contents

1. [Introduction](#introduction)
2. [What the Application Does](#what-the-application-does)
3. [Architecture](#architecture)
4. [Project Structure](#project-structure)
5. [How the Research Pipeline Works](#how-the-research-pipeline-works)
6. [File-by-File Explanation](#file-by-file-explanation)
   - [app.py](#apppy)
   - [pipeline.py](#pipelinepy)
   - [agent.py](#agentpy)
   - [tools.py](#toolspy)
   - [requirements.txt](#requirementstxt)
7. [Tools and Technologies](#tools-and-technologies)
8. [Important LangChain Concepts](#important-langchain-concepts)
9. [How to Run Locally](#how-to-run-locally)
10. [Deployment](#deployment)
11. [Limitations and Future Improvements](#limitations-and-future-improvements)
12. [Interview Preparation](#interview-preparation)

---

## Introduction

**Live demo:** [https://researchagents.streamlit.app](https://researchagents.streamlit.app)

The Multi-Agent Research System automates a basic end-to-end research process. Instead of asking one LLM to answer a question from its internal knowledge alone, the application divides the work into specialised stages:

- A **Search Agent** finds relevant web pages.
- A **Reader Agent** selects a relevant URL and extracts useful text from it.
- A **Writer Chain** turns the gathered material into a structured report.
- A **Critic Chain** reviews the report and provides a score, strengths, and areas for improvement.

The application uses a sequential Python pipeline to coordinate these stages. The agents can use their assigned tools, while the writer and critic are predictable prompt-based LLM chains.

## What the Application Does

A user enters a research topic in the Streamlit interface. The backend then:

1. Searches the web for recent and relevant information using Tavily.
2. Gives the search results to a reader agent, which chooses a relevant URL and calls the scraping tool.
3. Combines the search results and extracted page text.
4. Generates a report with an introduction, key findings, conclusion, and sources.
5. Evaluates the generated report and returns structured feedback.

The result is a research report accompanied by a separate critique.

> **Important:** The system supports research assistance, not guaranteed fact verification. Search results, scraped pages, and generated reports should be checked against their original sources before being relied on.

## Architecture

```mermaid
flowchart TD
    U[User enters a research topic] --> UI[Streamlit interface: app.py]
    UI --> P[Research pipeline: pipeline.py]

    P --> S[Search Agent]
    S --> WS[web_search tool]
    WS --> TV[Tavily Search API]
    TV --> S

    S --> R[Reader Agent]
    R --> SU[scrape_url tool]
    SU --> WEB[Selected web page]
    WEB --> R

    R --> D[Combine search results and scraped content]
    D --> W[Writer Chain]
    W --> REP[Structured research report]
    REP --> C[Critic Chain]
    C --> FB[Score, strengths, improvement areas]
    FB --> UI
```

### High-level component responsibilities

| Component | Responsibility |
|---|---|
| Streamlit (`app.py`) | Collects the topic and displays the results |
| Pipeline (`pipeline.py`) | Controls the order of execution and passes data between stages |
| Search Agent | Decides how to search for the topic using its assigned tool |
| Reader Agent | Chooses a relevant URL and reads it using its assigned tool |
| Writer Chain | Produces the research report from the gathered material |
| Critic Chain | Evaluates the report and produces feedback |
| Tavily | Performs web search and returns search results |
| Requests + BeautifulSoup | Fetches and extracts readable text from web pages |
| Groq | Hosts the LLM used by the agents and chains |

## Project Structure

```text
multi-agent-research-system/
│
├── app.py                  # Streamlit user interface
├── pipeline.py             # Orchestrates the research workflow
├── agent.py                # LLM setup, agents, writer and critic chains
├── tools.py                # Web search and web-page scraping tools
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── .env                    # Local API keys (not committed)
└── .streamlit/
    └── secrets.toml        # Optional local Streamlit secrets (not committed)
```

The `.env` and `.streamlit/secrets.toml` files are local configuration files. They should not be committed to the public repository.

---

## How the Research Pipeline Works

The workflow is coordinated by `build_research_pipeline(topic)` in `pipeline.py`.

### Step 1 — Search

The pipeline creates the Search Agent and invokes it with the user's topic.

The agent has access to the `web_search` tool. It is instructed to use that tool and return titles, URLs, and snippets.

**Input:** Research topic  
**Tool:** `web_search(query)`  
**Output:** Search result text containing titles, URLs, and snippets

### Step 2 — Read a source

The pipeline creates the Reader Agent and supplies it with the search results.

The reader is instructed to identify a relevant URL and use `scrape_url(url)` to extract the page text.

**Input:** Search results  
**Tool:** `scrape_url(url)`  
**Output:** Extracted page text, limited to 3,000 characters by the current scraper implementation

The reader stage currently receives a shortened portion of the search result text in the pipeline. This is a simple implementation; a future version could parse the URLs explicitly and select or scrape multiple sources.

### Step 3 — Write the report

The pipeline combines the search results and scraped content into one research context. It passes this context and the original topic to `writer_chain`.

The writer prompt requests:

- Introduction
- At least three well-explained key findings
- Conclusion
- Sources containing the URLs found in the research material

**Input:** Topic and combined research material  
**Output:** A structured research report as a string

### Step 4 — Critique the report

The pipeline passes the report to `critic_chain`.

The critic is asked to return:

- A score out of 10
- Strengths
- Areas to improve
- A one-line verdict

**Input:** Generated report  
**Output:** Critic feedback as a string

### Pipeline state

The pipeline uses a Python dictionary named `state` to keep intermediate and final results:

| State key | What it stores |
|---|---|
| `search_result` | Output from the Search Agent |
| `scraped_content` | Output from the Reader Agent |
| `report` | Output from the Writer Chain |
| `feedback` | Output from the Critic Chain |

The function returns this dictionary to the caller, allowing the Streamlit interface to display the different outputs.

---

## File-by-File Explanation

### `app.py`

**Purpose:** This is the Streamlit entry point and presentation layer.

It is responsible for the user-facing application. It typically:

1. Imports Streamlit and the pipeline function.
2. Configures the page title and layout.
3. Collects a research topic from the user.
4. Calls the research pipeline when the user starts research.
5. Displays the generated report and critic feedback.
6. Shows progress or status messages while the pipeline runs.

Run the application locally with:

```bash
streamlit run app.py
```

**Separation of responsibility:** `app.py` should focus on the UI. The research logic belongs in `pipeline.py`, and the agent/tool definitions belong in their respective modules.

### `pipeline.py`

**Purpose:** This file is the orchestrator. It connects the individual agents and chains into one end-to-end workflow.

#### `build_research_pipeline(topic: str) -> dict`

This is the main application workflow.

- Accepts the research topic as a string.
- Creates an empty `state` dictionary.
- Builds and invokes the Search Agent.
- Saves the search output in `state["search_result"]`.
- Builds and invokes the Reader Agent using the search output.
- Saves the extracted content in `state["scraped_content"]`.
- Combines search results and scraped content into a research context.
- Invokes the Writer Chain and saves the report.
- Invokes the Critic Chain and saves the feedback.
- Returns the completed state dictionary.

The function is synchronous: each stage completes before the next stage begins.

#### Main execution guard

```python
if __name__ == "__main__":
    topic = input("Enter research topic:- ")
    build_research_pipeline(topic)
```

This allows the pipeline to be run directly from the terminal. When `pipeline.py` is imported by another module, such as `app.py`, the interactive terminal input does not run.

### `agent.py`

**Purpose:** This file configures the language model and defines the two agents and two LLM chains.

#### Model configuration — `llm`

The project uses `ChatGroq` with the model identifier:

```python
model="openai/gpt-oss-20b"
```

The model is configured with temperature `0`, which favours more consistent and less random outputs.

The same configured model instance is reused by both agents and both chains.

The API key is read from Streamlit secrets or an environment variable, depending on the configuration code in the project.

#### `built_search_agent()`

Creates and returns a LangChain agent with:

- The configured LLM
- The `web_search` tool
- A system prompt instructing it to search for the user's topic and return titles, URLs, and snippets

The function creates the agent; the agent performs work when the pipeline invokes it.

#### `built_reader_agent()`

Creates and returns a LangChain agent with:

- The configured LLM
- The `scrape_url` tool
- A system prompt instructing it to identify a relevant URL from the supplied search results and scrape it

The reader agent is separate from the search agent so that its responsibility is focused on reading a source rather than discovering sources.

#### `writer_prompt`

A `ChatPromptTemplate` containing system and human messages.

The template accepts two variables:

- `{topic}` — the subject being researched
- `{research}` — the search results and scraped content

It instructs the model to write a structured research report.

#### `writer_chain`

```python
writer_chain = writer_prompt | llm | StrOutputParser()
```

This is an LCEL chain. The pipe operator connects the stages:

1. `writer_prompt` formats the input variables into chat messages.
2. `llm` sends those messages to the Groq model.
3. `StrOutputParser()` extracts the model's text content as a Python string.

The pipeline calls it with `.invoke()`.

#### `critic_prompt`

A `ChatPromptTemplate` that accepts `{report}` and instructs the model to review the report.

It requests a score, strengths, areas to improve, and a one-line verdict.

#### `critic_chain`

```python
critic_chain = critic_prompt | llm | StrOutputParser()
```

This follows the same LCEL pattern as the writer chain, but its purpose is evaluation rather than report generation.

### `tools.py`

**Purpose:** This file contains the Python functions exposed to the agents as tools.

#### Tavily client

The `TavilyClient` is initialized with the Tavily API key. It provides access to Tavily's web-search service.

#### `web_search(query: str) -> str`

This function is decorated with `@tool`, making it available to a LangChain agent.

What it does:

1. Receives a search query.
2. Calls `tavily.search()` with the query and a maximum of five results.
3. Iterates over the returned results.
4. Extracts each result's title, URL, and content snippet.
5. Limits each snippet to 300 characters.
6. Joins the formatted results into one string and returns it.

**Why it exists:** The LLM does not independently fetch live web pages. It decides when to use the tool; the Python function performs the actual search through Tavily and returns the result to the agent.

#### `scrape_url(url: str) -> str`

This function is also decorated with `@tool`.

What it does:

1. Receives a URL selected by the Reader Agent.
2. Sends an HTTP GET request using `requests.get()`.
3. Uses a browser-like User-Agent header.
4. Parses the returned HTML using BeautifulSoup.
5. Removes `script`, `style`, `nav`, and `footer` elements.
6. Extracts readable text using `get_text()`.
7. Limits the returned text to 3,000 characters.
8. Returns an error message if scraping raises an exception.

**Why it exists:** Search snippets are short. Scraping lets the reader agent inspect more of a selected web page before the report is written.

**Current limitation:** Not every website allows scraping or returns its full content in the initial HTML response. Some sites require JavaScript, authentication, or special access. The current scraper is a basic HTML text extractor, not a universal web crawler.

### `requirements.txt`

**Purpose:** Lists the Python packages needed to install and run the project.

Typical dependencies used by this project include:

- `streamlit`
- `langchain`
- `langchain-core`
- `langchain-groq`
- `tavily-python`
- `python-dotenv`
- `requests`
- `beautifulsoup4`
- `rich`

The exact file in the repository is the source of truth. When adding a new import to the project, make sure its package is included in `requirements.txt` so deployment can install it.

---

## Tools and Technologies

| Technology | Role in this project |
|---|---|
| Python | Main programming language and pipeline implementation |
| Streamlit | Builds and hosts the interactive web application |
| LangChain | Provides agent, tool, prompt, and chain abstractions |
| LangChain `create_agent` | Creates tool-using agents |
| LangChain tools (`@tool`) | Exposes Python functions to agents |
| LangChain Expression Language (LCEL) | Composes prompt, model, and parser stages |
| Groq | Provides hosted LLM inference |
| GPT-OSS 20B | Language model used for agent decisions and report generation |
| Tavily | Web search API |
| Requests | Makes HTTP requests to web pages |
| BeautifulSoup | Parses HTML and extracts text |
| python-dotenv | Loads local environment variables from `.env` |
| Streamlit Secrets | Stores API keys in the deployed Streamlit environment |

---

## Important LangChain Concepts

### 1. What is an LLM?

A Large Language Model processes prompts and generates language-based responses. In this project, the LLM interprets the task, decides how to use an agent's available tools, writes the report, and evaluates the report.

### 2. What is an agent?

An agent combines an LLM with tools and instructions. The LLM can decide which available tool to call and what arguments to provide. The agent runtime executes the tool and returns its result to the model. The model can then continue reasoning or produce a final response.

In this project, the Search Agent and Reader Agent each have a specialised tool and responsibility.

### 3. What is a tool?

A tool is a normal Python function made available to an agent through a tool interface.

The `@tool` decorator exposes function information such as its name, description, and input schema. The model uses this information to decide whether and how to call the function.

The model does not execute the Python function itself. The LangChain runtime handles the tool call and executes the Python code.

### 4. What is `create_agent()`?

`create_agent()` constructs an agent runtime from a model, a set of tools, and optional instructions. In this project, it is used to create the Search Agent and Reader Agent.

Calling `built_search_agent()` constructs the agent. Calling `.invoke(...)` on that agent starts an execution.

### 5. What is LCEL?

LangChain Expression Language (LCEL) is a way to compose runnable components using the pipe operator (`|`).

For example:

```python
writer_chain = writer_prompt | llm | StrOutputParser()
```

This creates a sequence where the prompt is formatted, the LLM is called, and the output is parsed into a string.

### 6. Agent versus chain

| Agent | Chain |
|---|---|
| Can decide whether and which available tool to call | Executes a defined sequence of components |
| Useful for tasks requiring tool selection | Useful for predictable transformations |
| Used here for searching and reading | Used here for writing and critiquing |

### 7. What is orchestration?

Orchestration means coordinating multiple components and controlling how data moves between them.

Here, `build_research_pipeline()` is the orchestrator. It determines the order of the four stages and stores their outputs in a shared state dictionary.

**This is a sequential multi-agent workflow, not a fully autonomous multi-agent team.** The Python pipeline controls the overall order; each agent has autonomy over its own tool-using step.

---

## How to Run Locally

### Prerequisites

- Python installed
- A Groq API key
- A Tavily API key
- Git

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd multi-agent-research-system
```

### 2. Create and activate a virtual environment

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API keys

For local development, create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

The application can also use Streamlit secrets. If using `st.secrets` locally, create `.streamlit/secrets.toml`:

```toml
GROQ_API_KEY = "your_groq_api_key"
TAVILY_API_KEY = "your_tavily_api_key"
```

Do not commit either file.

### 5. Run the Streamlit application

```bash
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

---

## Deployment

The application is deployed using Streamlit Community Cloud.

**Live application:** [https://researchagents.streamlit.app](https://researchagents.streamlit.app)

General deployment steps:

1. Push the project to GitHub.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/).
3. Create an app and select the repository and branch.
4. Set the main file path to `app.py`.
5. Add `GROQ_API_KEY` and `TAVILY_API_KEY` in the app's Secrets settings.
6. Deploy the application.

Example Streamlit secrets:

```toml
GROQ_API_KEY = "your_groq_api_key"
TAVILY_API_KEY = "your_tavily_api_key"
```

Keep `.env`, `.streamlit/secrets.toml`, and all API credentials out of Git.

---

## Limitations and Future Improvements

The current implementation is a functional prototype. Potential improvements include:

1. **Multiple-source reading:** Extract URLs from search results and read several high-quality sources instead of relying on one selected URL.
2. **Source quality checks:** Evaluate source credibility, publication date, author, and relevance before using a page.
3. **Better error handling:** Handle API rate limits, timeouts, invalid URLs, blocked websites, and malformed responses with clear user-facing messages.
4. **Retry and fallback logic:** Retry temporary failures and continue when one source cannot be scraped.
5. **Streaming progress:** Stream agent-stage updates to the Streamlit UI rather than showing only a general loading state.
6. **Critic-driven revision:** Send the critic's feedback back to the writer and generate an improved report, possibly with a maximum revision count.
7. **Persistent research history:** Store topics, reports, sources, and feedback in a database.
8. **Export options:** Allow users to download reports as Markdown or PDF.
9. **Structured outputs:** Use validated schemas for report sections and critic feedback rather than relying only on free-form text.
10. **Security hardening:** Validate URLs before scraping, restrict unsafe destinations, and apply appropriate request and redirect controls.

---

## Interview Preparation

### Explain the project in 30–45 seconds

"I built a multi-agent research application using Python, LangChain, Groq, Tavily, and Streamlit. A user enters a research topic, and a Search Agent uses Tavily to find relevant web pages. A Reader Agent selects a URL and uses a custom scraping tool built with Requests and BeautifulSoup to extract page content. The search results and scraped content are passed to a Writer Chain, which generates a structured report. Finally, a Critic Chain evaluates the report and returns a score, strengths, and areas for improvement. I use a Python pipeline to orchestrate these stages and Streamlit as the user interface."

### Common interview questions

**Q1. Why did you use multiple agents instead of one LLM call?**

I separated the workflow into specialised responsibilities. Searching, reading, writing, and reviewing require different instructions and capabilities. This makes the workflow easier to understand, test, and extend. The search and reader stages need tools, while writing and reviewing can use defined prompt chains.

**Q2. Are all four stages agents?**

No. There are two tool-using agents: Search and Reader. Writer and Critic are LCEL chains. They all use the LLM, but only the first two are configured to select and call tools.

**Q3. What does Tavily do?**

Tavily is the external web-search service. The `web_search` Python tool calls Tavily's API and formats the returned titles, URLs, and snippets. The LLM decides when to call the tool, but Tavily performs the actual search.

**Q4. Does the LLM scrape websites?**

No. The Reader Agent chooses a URL and requests the `scrape_url` tool. Python Requests fetches the page, and BeautifulSoup parses the HTML and extracts text. The extracted text is returned to the agent.

**Q5. What is the purpose of `@tool`?**

It converts a Python function into a tool that a LangChain agent can call. The function's name, description, and type hints help define the tool's schema. The LangChain runtime executes the actual Python function when the model requests it.

**Q6. What is the difference between `invoke()` and defining an agent?**

Defining an agent constructs the runnable agent. Calling `.invoke()` supplies input and starts its execution. During execution, the agent may call tools and use their results before returning its final state.

**Q7. Why use LCEL for the writer and critic?**

Their tasks have a predictable sequence: format a prompt, call the LLM, and parse the result. LCEL expresses that sequence clearly and makes the components easy to reuse.

**Q8. How does information move between stages?**

The pipeline stores each stage's result in a Python dictionary called `state`. The reader receives the search output, the writer receives the search output plus scraped content, and the critic receives the writer's report.

**Q9. Is this a fully autonomous multi-agent system?**

No. It is a sequentially orchestrated multi-agent workflow. The Python function controls the order of stages, while the Search and Reader Agents make tool-use decisions within their own stages.

**Q10. What happens if a website cannot be scraped?**

The current scraper catches exceptions and returns an error message. A stronger production implementation would also check HTTP status codes, validate URLs, retry temporary errors, and try another source when scraping fails.

**Q11. How are API keys protected?**

Local keys are stored in `.env` or local Streamlit secrets files, which are excluded from Git. On Streamlit Community Cloud, credentials are configured through the app's Secrets settings rather than committed to the repository.

**Q12. What would you improve next?**

I would read multiple sources, add source-quality checks, stream stage-by-stage progress, add critic-driven report revision, and store research history. I would also strengthen URL validation and error handling.

---

## Key Takeaway

This project demonstrates practical integration of LLMs, tool calling, web search, web scraping, prompt engineering, LCEL chains, sequential orchestration, and deployment with Streamlit.

**Live demo:** [https://researchagents.streamlit.app](https://researchagents.streamlit.app)
