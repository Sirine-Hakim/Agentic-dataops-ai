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

## Protocols and Interoperability

DataSentinel AI is designed to integrate standardized
protocols for interoperable AI systems.

### Model Context Protocol (MCP)

MCP servers will expose SQL, data quality, and retrieval
tools to AI agents through standardized interfaces.

### Agent-to-Agent Protocol (A2A)

A2A will enable independent agents to discover each other,
delegate investigations, exchange results, and track tasks.

### Advanced Agent Capabilities

- ReAct agents and tool calling.
- Stateful orchestration using LangGraph.
- Context and memory management.
- Agentic RAG with ChromaDB.
- Knowledge Graph and graph-enhanced retrieval.
- Evidence-based validation and self-correction.
- Human-in-the-loop workflows.


## 15. Author

Sirine Hakim

Data Science & Machine Learning | AI Engineering | Generative AI

GitHub: https://github.com/Sirine-Hakim