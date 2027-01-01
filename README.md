# Agentic-dataops-ai
An agentic AI system for autonomous data anomaly detection, root cause analysis, and incident investigation using LangGraph and LLMs


# DataSentinel AI – Agentic DataOps

An autonomous multi-agent AI system designed for data quality
monitoring, anomaly detection, root cause analysis, and intelligent
incident investigation.

## 1. Project Overview

Modern data-driven organizations rely on complex data pipelines
and databases. Data quality issues, missing transactions,
duplicated records, and pipeline failures can lead to incorrect
business decisions.

DataSentinel AI aims to automate the investigation of data
incidents using specialized AI agents capable of planning,
executing tools, validating hypotheses, and generating
evidence-based reports.

Unlike traditional chatbots, the proposed system will actively
interact with databases, analyze data, inspect logs, and adapt
its investigation strategy based on intermediate results.

## 2. Project Objectives

- Build an intelligent multi-agent investigation system.
- Detect data quality issues and business anomalies.
- Generate and execute SQL queries using LLM-powered agents.
- Investigate the root causes of data incidents.
- Integrate document retrieval through Agentic RAG.
- Validate hypotheses and reduce hallucinations.
- Generate structured incident reports.
- Evaluate agent performance and monitor execution traces.

## 3. Use Case

A business analyst notices an unexpected drop in daily revenue
and asks:

> Why did our revenue decrease by 35% today?

The proposed AI system will:

1. Analyze historical sales data.
2. Execute SQL queries to investigate the anomaly.
3. Check data quality and transaction consistency.
4. Inspect ETL pipeline logs.
5. Identify potential root causes.
6. Verify findings against available evidence.
7. Generate an investigation report with recommendations.

## 4. Target Multi-Agent Architecture

The following architecture represents the planned system.

```mermaid
flowchart TD
    U[User Question] --> S[Supervisor Agent]

    S --> SQL[SQL Agent]
    S --> DQ[Data Quality Agent]
    S --> LOG[Log and RAG Agent]

    SQL --> C[Critic Agent]
    DQ --> C
    LOG --> C

    C --> V{Sufficient evidence?}

    V -->|No| S
    V -->|Yes| R[Reporter Agent]

    R --> F[Final Incident Report]
```

### Agent Responsibilities

| Agent | Responsibility |
|---|---|
| Supervisor Agent | Investigation planning and orchestration |
| SQL Agent | SQL query generation and database investigation |
| Data Quality Agent | Detection of missing values and inconsistencies |
| Log and RAG Agent | Log analysis and document retrieval |
| Critic Agent | Hypothesis validation and evidence verification |
| Reporter Agent | Structured incident report generation |

## 5. Technology Stack

### Currently used

| Technology | Purpose |
|---|---|
| Python 3.12 | Main programming language |
| Pandas | Data manipulation and analysis |
| Faker | Synthetic data generation |
| NumPy | Numerical data processing |
| Pytest | Automated testing |
| SQLAlchemy | Database integration preparation |
| Git and GitHub | Version control |

### Planned technologies

| Technology | Purpose |
|---|---|
| SQLite | Initial relational database |
| PostgreSQL | Advanced database integration |
| LangGraph | Multi-agent orchestration |
| LangChain | LLM and tool integration |
| OpenAI or local LLM | Agent reasoning |
| FAISS or ChromaDB | Vector search and document retrieval |
| FastAPI | REST API |
| Streamlit | Interactive user interface |
| Langfuse | LLM observability |
| DeepEval | AI system evaluation |
| Docker | Containerization |
| GitHub Actions | Continuous integration |

## 6. Project Structure

```text
Agentic-dataops-ai/
├── data/
│   └── raw/
│       ├── customers.csv
│       ├── products.csv
│       ├── orders.csv
│       ├── order_items.csv
│       └── payments.csv
├── scripts/
│   └── generate_dataset.py
├── tests/
│   └── test_dataset.py
├── .gitignore
├── requirements.txt
└── README.md
```

The CSV files are generated locally and can be reproduced
using the dataset generation script.

## 7. Phase 1 – Project Initialization

The initial project setup includes:

- GitHub repository initialization.
- Python virtual environment configuration.
- Dependency management using requirements.txt.
- Directory organization.
- Git ignore configuration.

A virtual environment is used to isolate project dependencies
and ensure a reproducible development environment.

## 8. Phase 2 – Synthetic Dataset Generation

### 8.1. Objective

Before developing the AI agents, a structured and reliable
business dataset is required.

A synthetic e-commerce dataset was created to reproduce
realistic business relationships without exposing confidential
or personal data.

### 8.2. Dataset Description

The dataset contains five interconnected tables.

| Dataset | Number of records | Description |
|---|---:|---|
| customers | 1,000 | Synthetic customer information |
| products | 100 | Product catalog and prices |
| orders | 10,000 | Customer purchase transactions |
| order_items | 10,000–40,000 | Individual items within orders |
| payments | 10,000 | Payment transaction records |

Transactions are generated over a period of 90 days,
starting on September 1, 2026.

### 8.3. Relational Data Model

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : appears_in
    ORDERS ||--|| PAYMENTS : has

    CUSTOMERS {
        int customer_id PK
        string name
        string email
        string city
    }

    PRODUCTS {
        int product_id PK
        string name
        string category
        int price_cents
    }

    ORDERS {
        int order_id PK
        int customer_id FK
        datetime order_date
        int total_amount_cents
    }

    ORDER_ITEMS {
        int item_id PK
        int order_id FK
        int product_id FK
        int quantity
        int unit_price_cents
        int subtotal_cents
    }

    PAYMENTS {
        int payment_id PK
        int order_id FK
        int amount_cents
        string payment_method
        string status
    }
```

### 8.4. Implementation

The dataset generation script is located at:

` scripts/generate_dataset.py `

It performs the following operations:

1. Generates synthetic customers using Faker.
2. Creates a product catalog with randomized prices.
3. Generates customer orders and associated products.
4. Calculates order subtotals and total amounts.
5. Generates corresponding payment transactions.
6. Converts Python records into Pandas DataFrames.
7. Exports the DataFrames into CSV files.

### 8.5. Technical Design Decisions

#### Synthetic data

Synthetic data enables controlled experiments while avoiding
the use of confidential business information.

#### Reproducibility

A fixed random seed of 42 is used to reproduce the dataset
when running the generator with the same environment.

#### Financial accuracy

Monetary values are stored as integer cents rather than
floating-point numbers to avoid floating-point rounding errors.

#### Referential integrity

Orders reference existing customers, and order items reference
existing orders and products.

#### Baseline dataset

All orders initially have corresponding successful payments.

This clean dataset will serve as a baseline before deliberately
introducing anomalies for agent evaluation.

## 9. Phase 2 – Data Quality Validation

### 9.1. Objective

Before importing the generated dataset into a database,
automated tests ensure its structural and financial consistency.

The testing framework is Pytest.

Test file:

` tests/test_dataset.py `

### 9.2. Implemented Tests

| Test | Description |
|---|---|
| test_dataset_sizes | Validates expected dataset volumes |
| test_no_missing_values | Detects missing values |
| test_primary_keys | Checks primary key uniqueness |
| test_foreign_keys | Validates referential integrity |
| test_financial_consistency | Verifies order totals and payment amounts |

### 9.3. Expected Result

All five tests should pass on the clean dataset.

These tests will provide a reliable baseline for future
anomaly detection and AI agent evaluation.

## 10. Installation and Usage

### Prerequisites

- Python 3.12
- Git

### Clone the repository

```bash
git clone https://github.com/Sirine-Hakim/Agentic-dataops-ai.git
cd Agentic-dataops-ai
```

### Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Generate the dataset

```bash
python scripts/generate_dataset.py
```

The generated CSV files will be available in:

```text
data/raw/
```

### Run automated tests

```bash
python -m pytest tests/ -v
```

## 11. Planned Incident Scenarios

The following anomalies will be introduced in future phases:

| Incident | Expected Investigation |
|---|---|
| Missing transactions | Detect incomplete data ingestion |
| Duplicate orders | Identify duplicated business records |
| Incorrect order totals | Detect financial inconsistencies |
| Revenue drop | Investigate business or pipeline anomalies |
| Failed ETL pipeline | Analyze logs and identify failures |
| Orphan records | Detect referential integrity violations |

Each incident will have a known root cause to support
objective evaluation of the AI agents.

## 12. Evaluation Strategy

The planned evaluation framework will measure:

- Anomaly detection accuracy.
- Root cause identification accuracy.
- SQL execution success rate.
- Evidence-grounded responses.
- Hallucination rate.
- Agent execution time.
- LLM token consumption and cost.

No AI agent performance results are available yet.

## 13. Development Roadmap

- [x] Project initialization
- [x] Python environment configuration
- [x] Synthetic dataset generation
- [x] Data quality test implementation
- [ ] Database creation and data ingestion
- [ ] SQL and data quality tools
- [ ] Anomaly injection
- [ ] First LLM-powered agent
- [ ] LangGraph multi-agent orchestration
- [ ] Agentic RAG integration
- [ ] Critic agent and self-validation
- [ ] Agent evaluation and observability
- [ ] FastAPI backend
- [ ] Streamlit dashboard
- [ ] Docker and CI/CD

## 14. Current Project Status

The project is currently in the data preparation phase.

The synthetic dataset generation and data quality tests
have been implemented.

The next step is to import the validated dataset into a
relational database and develop the tools required by
the future AI agents.


## Phase 4 – SQL Tool Development

### Objective

Provide controlled database access through reusable Python
tools that will be exposed to future LLM-powered agents.

### Implemented Tools

| Tool | Description |
|---|---|
| get_database_schema | Retrieves database structure and relationships |
| execute_sql | Executes authorized read-only SQL queries |

### Safety Guardrails

- Read-only database connection.
- SQL operation authorization.
- Business table allowlist.
- Result size limitation.
- Query execution time interruption.
- Rejection of database modification queries.

### Automated Testing

Five additional tests verify schema retrieval, SQL execution,
result truncation, and rejection of destructive queries.

### Next Step

Integrate these tools with an LLM through tool calling,
allowing an AI agent to generate and execute SQL queries.

## Protocols, Interoperability and Agentic AI Architecture

DataSentinel AI is designed as a modular and interoperable
multi-agent system, combining standardized communication
protocols, intelligent orchestration, and advanced retrieval
mechanisms.

### 1. Target System Architecture

The following diagram represents the planned architecture
of the complete system.

```mermaid
flowchart TD
    U[User] --> UI[Streamlit / FastAPI]
    UI --> S[Supervisor Agent - LangGraph]

    S <-->|A2A| SQL[SQL Agent]
    S <-->|A2A| DQ[Data Quality Agent]
    S <-->|A2A| RAG[RAG Agent]

    SQL <-->|MCP| MS[SQL MCP Server]
    DQ <-->|MCP| MQ[Data Quality MCP Server]
    RAG <-->|MCP| MR[Retrieval MCP Server]

    MS --> DB[(SQLite / PostgreSQL)]
    MQ --> LOG[Data and ETL Logs]
    MR --> VDB[(ChromaDB)]
    MR --> KG[Knowledge Graph]

    S --> C[Critic Agent]
    C --> V{Sufficient evidence?}

    V -->|No| S
    V -->|Yes| R[Reporter Agent]

    R --> F[Final Incident Report]

    classDef agents fill:#ede9fe,stroke:#8b5cf6,color:#333
    classDef mcp fill:#dbeafe,stroke:#3b82f6,color:#333
    classDef data fill:#dcfce7,stroke:#16a34a,color:#333

    class S,SQL,DQ,RAG,C,R agents
    class MS,MQ,MR mcp
    class DB,LOG,VDB,KG data
```

### 2. Technology Integration

| Technology | Application in DataSentinel AI |
|---|---|
| MCP Server | Expose SQL, data quality and retrieval tools |
| MCP Client | Discover and invoke available tools |
| A2A | Communication and task delegation between independent agents |
| Agentic RAG | Retrieve relevant logs, procedures and technical documents |
| ChromaDB | Store embeddings and perform vector similarity search |
| Knowledge Graph | Represent dependencies between data sources, tables and ETL pipelines |
| GraphRAG | Enrich document retrieval with graph relationships |
| ReAct | Alternate between agent decisions, tool actions and observations |
| LangGraph | Stateful agent orchestration and conditional workflows |
| Context Management | Manage conversation history, evidence, hypotheses and context budget |
| Human-in-the-loop | Allow human intervention and approval |
| Langfuse | Monitor agent execution and LLM traces |
| DeepEval | Evaluate the quality of agent-generated responses |

### 3. Model Context Protocol (MCP)

#### 3.1. Definition

The Model Context Protocol is a standardized protocol
that enables AI applications to discover and interact
with external tools, resources, and services.

In DataSentinel AI, MCP provides a standardized interface
between AI agents and the underlying data infrastructure.

#### 3.2. Architecture Without MCP

```mermaid
flowchart TD
    A[LangGraph Agent]
    B[Python SQL Tools]
    C[(SQLite Database)]

    A -->|Direct function call| B
    B --> C

    classDef agent fill:#ede9fe,stroke:#8b5cf6,color:#333
    classDef database fill:#dcfce7,stroke:#16a34a,color:#333

    class A agent
    class C database
```

Without MCP, the AI agent calls Python functions directly.
These tools are tightly integrated with the application.

#### 3.3. Architecture With MCP

```mermaid
flowchart TD
    A[LangGraph Agent]
    B[MCP Client]
    C[MCP Server]
    D[Python SQL Tools]
    E[(SQLite Database)]

    A <--> B
    B <-->|MCP Protocol| C
    C <--> D
    D <--> E

    classDef agent fill:#ede9fe,stroke:#8b5cf6,color:#333
    classDef mcp fill:#dbeafe,stroke:#3b82f6,color:#333
    classDef database fill:#dcfce7,stroke:#16a34a,color:#333

    class A agent
    class B,C mcp
    class E database
```

With MCP, the agent communicates with a standardized
server that exposes reusable tools.

This approach separates agent reasoning and orchestration
from tool implementation and database access.

#### 3.4. Benefits of MCP

| Without MCP | With MCP |
|---|---|
| Direct Python function calls | Standardized tool invocation |
| Application-specific integration | Interoperable integration |
| Tools tightly coupled to the application | Decoupled tool services |
| Manual tool configuration | Dynamic tool discovery |
| Limited external integration | Reusable tools across multiple compatible clients |

#### 3.5. MCP Tool Execution Workflow

Example user question:

> What is the total revenue of the company?

```mermaid
sequenceDiagram
    actor U as User
    participant A as LangGraph Agent
    participant C as MCP Client
    participant S as MCP Server
    participant D as SQLite Database

    U->>A: What is the total revenue?

    A->>C: Discover available tools
    C->>S: List tools
    S-->>C: get_database_schema and execute_sql

    A->>C: Request database schema
    C->>S: get_database_schema
    S-->>C: Table definitions
    C-->>A: Database schema

    A->>C: Execute generated SQL query
    C->>S: execute_sql
    S->>D: Read-only SQL query
    D-->>S: Query results
    S-->>C: Structured results
    C-->>A: Investigation results

    A-->>U: Total revenue with explanation
```

This workflow illustrates how an agent will dynamically
discover tools, retrieve database information, generate
SQL queries, and produce evidence-based answers.

### 4. SQL MCP Server

#### 4.1. Objective

Expose existing Python SQL tools through the Model
Context Protocol without duplicating business logic.

#### 4.2. Exposed Tools

| Tool | Description |
|---|---|
| get_database_schema | Returns table structures and foreign key relationships |
| execute_sql | Executes authorized read-only SQL queries |

The MCP server reuses the SQL tools implemented in:

`tools/sql_tools.py`

#### 4.3. Safety Guardrails

All SQL operations must respect the following restrictions:

- Read-only database connection.
- Authorized SQL operations.
- Business table allowlist.
- Maximum result size.
- Query execution time limitation.
- Rejection of database modification queries.

For local development, the server listens only on localhost.
Additional authentication and authorization controls would
be required before exposing it to external clients.

#### 4.4. MCP SDK Installation

The implementation uses the official MCP Python SDK v2.

```bash
pip install "mcp>=2,<3"
```

#### 4.5. Server Implementation

Server file:

`mcp_servers/sql_server.py`

```python
from mcp.server import MCPServer
from tools import sql_tools

mcp = MCPServer("DataSentinel SQL Server")


@mcp.tool()
def get_database_schema() -> dict:
    """Retrieve the database schema."""

    return sql_tools.get_database_schema()


@mcp.tool()
def execute_sql(query: str, max_rows: int = 100) -> dict:
    """Execute a read-only SQL query."""

    return sql_tools.execute_sql(query, max_rows)


if __name__ == "__main__":

    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8001
    )
```

#### 4.6. Running the MCP Server

```bash
python -m mcp_servers.sql_server
```

Local MCP endpoint:

`http://127.0.0.1:8001/mcp`

The server uses the Streamable HTTP transport.

#### 4.7. MCP Client

The next implementation step consists of developing
a dedicated MCP client capable of:

- Connecting to the MCP server.
- Discovering available tools.
- Retrieving tool descriptions and input schemas.
- Executing SQL tools.
- Processing structured results.
- Handling execution errors.

This client will then be integrated into the first
LangGraph-powered agent.

### 5. Agent-to-Agent Protocol (A2A)

#### 5.1. Definition

A2A is a protocol designed to enable communication,
collaboration, and task delegation between independent
AI agents.

Each agent can expose its capabilities and skills
through an Agent Card.

#### 5.2. Planned A2A Architecture

```mermaid
flowchart TD
    S[Supervisor Agent]

    S <-->|A2A| SQL[SQL Agent]
    S <-->|A2A| DQ[Data Quality Agent]
    S <-->|A2A| RAG[RAG Agent]

    SQL --> E[SQL Investigation Results]
    DQ --> Q[Data Quality Findings]
    RAG --> D[Documentary Evidence]

    E --> C[Evidence Validation]
    Q --> C
    D --> C

    C --> R[Incident Report]

    classDef agent fill:#ede9fe,stroke:#8b5cf6,color:#333
    classDef result fill:#dcfce7,stroke:#16a34a,color:#333

    class S,SQL,DQ,RAG agent
    class E,Q,D,R result
```

The A2A implementation will require independently
accessible agent services, standardized messages,
Agent Cards, and task management.

#### 5.3. MCP vs A2A

```mermaid
flowchart LR
    subgraph MCP[Model Context Protocol]
        A[AI Agent] <-->|MCP| T[Tools and Data]
    end

    subgraph A2A[Agent-to-Agent Protocol]
        B[Supervisor Agent] <-->|A2A| C[Specialized Agent]
    end
```

| Feature | MCP | A2A |
|---|---|---|
| Main purpose | Tool and resource integration | Agent collaboration |
| Communication | AI application to tool server | Between independent agents |
| Discovery | Tools and resources | Agent Cards and skills |
| Execution | Tool calls | Task delegation and messages |
| Role in DataSentinel | Database and retrieval access | Multi-agent investigation |

### 6. ReAct Agent and LangGraph

LangGraph will be used to orchestrate stateful,
LLM-powered investigation workflows.

The first agent will implement a ReAct-style loop
that alternates between model decisions,
tool execution, and observations.

```mermaid
flowchart TD
    U[User Question] --> L[LLM Node]

    L --> D{Tool required?}

    D -->|Yes| T[Tool Node]
    T --> M[MCP Client]
    M --> S[MCP Server]
    S --> O[Observation]

    O --> L

    D -->|No| R[Final Answer]
```

This architecture allows the agent to execute multiple
tools and adapt its investigation according to the
retrieved evidence.

### 7. Context and Memory Management

The agent state will track:

- User requests.
- Conversation history.
- Investigation hypotheses.
- Executed tool calls.
- Retrieved evidence.
- Intermediate findings.
- Error messages.
- Investigation status.

Context summarization and token budget management
will be introduced to control the amount of information
provided to the LLM.

### 8. Agentic RAG and Graph-Enhanced Retrieval

The planned retrieval system combines semantic search
with data lineage and dependency relationships.

```mermaid
flowchart TD
    U[Investigation Question] --> A[RAG Agent]

    A --> V[Vector Search]
    A --> G[Knowledge Graph Search]

    V --> C[(ChromaDB)]
    G --> K[Data Lineage Graph]

    C --> E[Relevant Documents]
    K --> L[Related Pipelines and Tables]

    E --> F[Evidence Aggregation]
    L --> F

    F --> R[Grounded Investigation Result]
```

The knowledge graph will represent relationships between:

- Data sources.
- Database tables.
- ETL pipelines.
- Business metrics.
- Data incidents.
- Technical documentation.

Graph-enhanced retrieval will help the agent identify
relationships and dependencies that vector similarity
search alone may not capture.

### 9. Extended Development Roadmap

| Phase | Objective | Status |
|---|---|---|
| 1 | Synthetic dataset generation | Completed |
| 2 | Dataset validation and SQLite integration | Completed |
| 3 | SQL tools and safety guardrails | In progress |
| 4 | MCP server and client | In progress |
| 5 | First LangGraph ReAct agent | Planned |
| 6 | Anomaly injection and detection | Planned |
| 7 | Agentic RAG and ChromaDB | Planned |
| 8 | Context and memory management | Planned |
| 9 | Knowledge Graph and GraphRAG | Planned |
| 10 | LangGraph multi-agent orchestration | Planned |
| 11 | A2A communication and Agent Cards | Planned |
| 12 | Evaluation, observability and human-in-the-loop | Planned |
| 13 | FastAPI, Streamlit, Docker and CI/CD | Planned |

### 10. Official Documentation

- [Model Context Protocol](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://py.sdk.modelcontextprotocol.io/)
- [A2A Protocol](https://a2a-protocol.org/)
- [LangGraph](https://reference.langchain.com/python/langgraph/)
- [LangChain](https://docs.langchain.com/)

### 11. Current Implementation Status

The data generation, data quality validation, and SQLite
database integration phases have passed eight automated tests.

SQL tool development and MCP integration represent the
current development phase.

The complete multi-agent architecture, A2A communication,
and graph-enhanced retrieval are planned capabilities
that will be implemented and evaluated progressively.

## Automated Test Results

All 17 automated tests passed successfully.

| Test Category | Passed Tests |
|---|---:|
| Dataset Quality | 5 |
| SQLite Database Integrity | 3 |
| SQL Tools and Safety Guardrails | 5 |
| MCP Integration | 4 |
| **Total** | **17** |

The MCP server and client integration has been successfully
validated.

The next development phase focuses on LangGraph orchestration
and the implementation of the first LLM-powered ReAct agent.


## LangGraph SQL ReAct Agent

### Objective

Implement an LLM-powered agent capable of autonomous
SQL tool selection and evidence-based data investigation.

### Technologies

- LangGraph
- LangChain
- Ollama
- Qwen2.5 7B Instruct
- Model Context Protocol (MCP)
- SQLite

### Agent Architecture

```mermaid
flowchart TD
    A[User Question] --> B[LLM Node - Qwen2.5]
    B --> C{Tool Calling?}
    C -->|Yes| D[ToolNode]
    D --> E[MCP Client]
    E --> F[MCP Server]
    F --> G[(SQLite)]
    G --> H[Tool Result]
    H --> B
    C -->|No| I[Final Answer]
```

### First Successful Execution

**User Question**

How many orders are stored in the database?

**Tool Execution Trace**

1. get_database_schema
2. execute_sql

**Generated SQL Query**

```sql
SELECT COUNT(*) AS order_count FROM orders;
```

**Agent Response**

The database contains 10,000 orders.

### Implemented Capabilities

- Stateful LangGraph orchestration.
- Conditional routing.
- LLM-powered tool selection.
- Autonomous SQL query generation.
- MCP client-server integration.
- Local LLM inference.
- Tool execution tracing.
- Read-only database access.

### Running the Agent

Start the MCP server:

```bash
python -m mcp_servers.sql_server
```

Run the agent in a separate terminal:

```bash
python -m agents.sql_agent
```

### Workflow Testing

Deterministic tests cover tool execution, conditional
routing, and recovery after SQL tool errors.

These tests validate the workflow independently of the
actual LLM's response quality.

## Incident Simulation and Anomaly Injection

### Objective

Create controlled data incidents with known root
causes to evaluate autonomous AI investigations.

### Incident INC001 – Missing Payments

- Anomaly type: Missing payment records.
- Number of affected records: 30.
- Simulated root cause: ETL payment batch timeout.
- Evidence: Synthetic ETL logs.
- Evaluation: Ground truth JSON file.

### Design Decisions

The clean database remains unchanged.

A separate SQLite snapshot is created for each incident,
allowing reproducible experiments and objective evaluation.

Ground truth is stored separately from operational
data and is not exposed to the AI agents.

### Incident Generation

Run `python scripts/inject_anomalies.py` to generate
the incident database, ETL logs and evaluation data.

## Data Quality Agent

The Data Quality Agent performs automated investigations
of data anomalies using a local LLM, LangGraph, ReAct,
and dedicated MCP tools.

### Capabilities

- Detection of missing payment records.
- Identification of financial inconsistencies.
- Calculation of anomaly rates and affected amounts.
- Evidence-based investigation reports.
- Read-only access to isolated incident datasets.

### Investigation workflow

```mermaid
flowchart TD
    A[User Investigation Request] --> B[Data Quality Agent]
    B --> C[Local LLM - Qwen 2.5]
    C --> D[LangGraph ReAct Workflow]
    D --> E[Data Quality MCP Server]
    E --> F[Missing Payments Detection]
    E --> G[Payment Mismatch Detection]
    F --> H[(SQLite Incident Database)]
    G --> H
    H --> I[Investigation Evidence]
    I --> D
    D --> J[Investigation Report]
```

### Incident INC001 - Investigation Results

| Metric | Result |
|---|---:|
| Total orders | 10,000 |
| Missing payments | 30 |
| Anomaly rate | 0.3% |
| Affected amount | EUR 38,598.84 |
| Payment amount mismatches | 0 |

The underlying root cause requires further investigation
using ETL logs and operational documentation.

### Automated Testing

- Dataset and database validation.
- Secure SQL execution.
- MCP client/server integration.
- LangGraph workflows with simulated LLM responses.
- Incident generation and anomaly detection.
- Data Quality Agent integration tests.

**Current test status: 31 passed.**

## Agentic RAG and Root Cause Analysis

The RAG Agent investigates data incidents using local
embeddings, ChromaDB, MCP, and LangGraph ReAct workflows.

### Features

- Semantic retrieval over ETL logs and operational runbooks.
- Local embeddings using Nomic Embed Text.
- Evidence-based root cause analysis.
- Source citations and remediation recommendations.
- Separation between investigation and evaluation data.

### Architecture

```mermaid
flowchart TD
    A[ETL Logs and Runbooks] --> B[Ollama Embeddings]
    B --> C[(ChromaDB)]
    C <--> D[RAG MCP Server]
    D <--> E[RAG Agent]
    E --> F[Root Cause Analysis Report]
```

### Project Results

- 3 operational AI agents: SQL, Data Quality, RAG.
- 3 MCP servers.
- 10,000 simulated orders.
- 30 missing payment records detected.
- 35 automated tests passed.

## Knowledge Graph and GraphRAG

DataSentinel AI combines semantic retrieval with
knowledge graph traversal to enrich incident investigations.

### Features

- Directed knowledge graph using NetworkX.
- Data lineage and relational dependency modeling.
- Entity and relationship extraction from ETL logs.
- Graph-enhanced retrieval through MCP.
- Evidence-based analysis of pipeline failures.

### GraphRAG workflow

```mermaid
flowchart LR
    A[Investigation Query] --> B[ChromaDB Retrieval]
    B --> C[Entity Identification]
    C --> D[Knowledge Graph Traversal]
    D --> E[Enriched Context]
    E --> F[RAG Agent]
    F --> G[Root Cause Analysis]
```

### Current Results

- 3 operational AI agents.
- 3 MCP servers.
- 10,000 simulated orders.
- 30 missing payment records detected.
- Knowledge graph with 11 nodes and 11 relationships.
- 40 automated tests passed.

## REST API with FastAPI

DataSentinel AI exposes its multi-agent investigation
workflow through a REST API built with FastAPI.

The API provides a communication layer between the
agentic backend and the React/TypeScript frontend.

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | API health status |
| GET | /incidents | Available incidents |
| POST | /investigations | Run a multi-agent investigation |
| GET | /investigations | Investigation history |
| GET | /investigations/{run_id} | Investigation details |
| POST | /investigations/{run_id}/review | Human approval or rejection |
| GET | /investigations/{run_id}/evaluation | Evaluation metrics |

### Architecture

```mermaid
flowchart TD
    UI[React / TypeScript - Planned] --> API[FastAPI]
    API --> LG[LangGraph Orchestration]
    LG --> S[Supervisor Agent]
    S --> SQL[SQL Agent]
    S --> DQ[Data Quality Agent]
    S --> RAG[GraphRAG Agent]
    SQL --> MCP1[SQL MCP Server]
    DQ --> A2A[A2A Service]
    A2A --> MCP2[Data Quality MCP Server]
    RAG --> MCP3[RAG MCP Server]
    MCP1 --> DB[SQLite]
    MCP2 --> DB
    MCP3 --> KB[ChromaDB / Knowledge Graph]
    SQL --> C[Critic Agent]
    DQ --> C
    RAG --> C
    C --> R[Reporter Agent]
    R --> H[Human Approval]
    R --> ST[Investigation Storage]
```

### Start the REST API

```bash
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Swagger documentation:
http://127.0.0.1:8000/docs

### Current Evaluation Results

| Metric | Result |
|--------|--------|
| Specialized AI agents | 6 |
| Synthetic orders | 10,000 |
| Injected anomalies | 30 |
| Detected anomalies | 30 |
| Sample precision | 100% (5/5) |
| Evaluation checks | 5/5 |
| Incident evaluation score | 100% |
| Automated tests passed | 66 |

These results were obtained on the synthetic INC001
incident and do not establish generalization to
unseen production incidents.

Human approval is required before remediation.
No corrective action is automatically executed.


## Author

Sirine Hakim

Data Science & Machine Learning | AI Engineering | Generative AI

GitHub: https://github.com/Sirine-Hakim