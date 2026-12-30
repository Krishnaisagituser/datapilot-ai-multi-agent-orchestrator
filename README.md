# DataPilot AI

**A multi-agent data operations platform that routes natural-language requests to specialized AI agents.**

DataPilot AI demonstrates how a LangGraph supervisor can coordinate agents for AWS S3 data-lake operations, Python-based data analysis, and web research. It combines tool-calling LLM workflows with a simple interactive command-line entry point.

> Portfolio project: review the configuration and AWS permissions before connecting it to real data or cloud resources. The data-lake agent includes operations that can move and delete S3 objects.

## What it does

- **Routes requests** to a data-lake, analytics, or web-research agent.
- **Manages S3 data** with tools for listing, uploading, downloading, copying, moving, and deleting objects, plus bucket and directory management.
- **Analyzes data** with Python and Pandas.
- **Searches the web** through Tavily.
- **Uses a Databricks-hosted, OpenAI-compatible chat model** for agent reasoning and tool selection.

## Architecture

```text
User request
    |
    v
LangGraph supervisor
    |-- Data-lake agent ---- AWS S3 tools
    |-- Insights agent ----- Python / Pandas tool
    `-- Web research agent - Tavily search
             |
             v
    Databricks-hosted chat model
```

The supervisor classifies each request and invokes one specialist. Each specialist can call its tools and return a response to the supervisor's caller.

## Project structure

```text
.
├── agents/
│   ├── main_agent.py             # Supervisor and CLI entry point
│   ├── datalake_devagent.py      # AWS S3 operations agent
│   ├── insightsanalyst_agent.py  # Python data-analysis agent
│   └── webber_agent.py           # Web-search agent
├── models/
│   └── agent_schemas.py          # Agent state schemas
├── utils/
│   ├── awsdatalake.py            # AWS S3 data-lake implementation
│   ├── datalake_utils.py         # Storage interface
│   ├── llm.py                    # Databricks chat-model configuration
│   └── web_utils.py              # Tavily search integration
├── data/                         # Local data files (not tracked)
├── uploads/                      # Local files available to the analyst (not tracked)
├── logs/                         # Local run outputs (not tracked)
├── .env.example                  # Environment-variable template
├── pyproject.toml                # Python project and dependencies
└── uv.lock                       # Locked dependency versions
```

## Tech stack

| Area | Technology |
|---|---|
| Language | Python 3.11+ |
| Agent orchestration | LangGraph |
| LLM and tool integration | LangChain, `langchain-openai` |
| Model hosting | Databricks AI Gateway (OpenAI-compatible API) |
| Data lake | AWS S3 via Boto3 |
| Web research | Tavily |
| Data analysis | Pandas |
| Dependency management | uv |

## Maintainer

[Krishnaisagituser](https://github.com/Krishnaisagituser)

## Getting started

### Prerequisites

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/)
- A Databricks AI Gateway endpoint and token
- AWS credentials with only the S3 permissions you need for the operations you intend to use
- A Tavily API key to use web research

### Install

```powershell
uv sync
Copy-Item .env.example .env
```

Edit `.env` and set the credentials and endpoint required for the agents you plan to use:

```dotenv
DATABRICKS_TOKEN=
DATABRICKS_BASE_URL=
AWS_ACCESS_KEY=
AWS_SECRET_KEY=
AWS_REGION=
TAVILY_API_KEY=
```

Use your own Databricks endpoint and credentials. Do not commit `.env` or paste credentials into source files.

### Run

From the project root:

```powershell
uv run python -m agents.main_agent
```

Enter a request when prompted. The selected agent may require additional service credentials depending on the request.

## Data and safety

- Keep private, customer, or business data out of Git. `data/`, `uploads/`, and `logs/` are excluded by `.gitignore`.
- The S3 agent can modify and delete remote objects. Test with a non-production bucket and narrowly scoped AWS permissions.
- Review every tool action and confirm that the configured LLM and search providers are approved for the data you send them.

## Current scope

This repository is a prototype demonstrating multi-agent routing and tool use. It does not currently include a web UI, automated test suite, or production deployment configuration.
