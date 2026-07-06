# Autonomous Document Agent

An autonomous AI agent that understands natural-language business requests, creates its own execution plan, executes the required work, performs a quality self-check, and generates a professionally formatted Microsoft Word (`.docx`) document.

The project demonstrates autonomous planning, decision-making, multi-step execution, validation, recovery logic, and deterministic tool usage through a Python FastAPI API.

---

## Overview

The Autonomous Document Agent accepts a natural-language request such as:

> Create a professional project plan for launching an AI-powered customer support chatbot within 8 weeks.

The system then autonomously:

1. Analyzes the request.
2. Determines the most appropriate document type.
3. Identifies missing information.
4. Makes reasonable assumptions when information is unavailable.
5. Generates its own dynamic 3–5 step execution plan.
6. Executes the complete plan.
7. Performs a deterministic quality self-check.
8. Generates a polished Microsoft Word document.
9. Returns the execution details and document download URL.

The task list is not hardcoded. The planner dynamically determines the work required based on each user request.

---

## Key Features

* Natural-language request handling
* Autonomous task planning
* Dynamic 3–5 step TODO generation
* Missing-information detection
* Reasonable assumption generation
* Capability-aware planning
* Batched multi-step execution
* Deterministic reflection and self-check
* Retry and fallback logic
* Professional Microsoft Word generation
* Markdown-to-DOCX conversion
* Automatic Word table generation
* Request validation using Pydantic
* REST API built with FastAPI
* Interactive API testing through Swagger UI

---

## System Architecture

```text
                    User Request
                         │
                         ▼
                  POST /agent API
                         │
                         ▼
                Request Validation
                     Pydantic
                         │
                         ▼
                  Planner Agent
              ┌──────────┼──────────┐
              │          │          │
              ▼          ▼          ▼
        Document Type   Missing    Reasonable
                        Information Assumptions
              │          │          │
              └──────────┼──────────┘
                         │
                         ▼
              Dynamic 3–5 Task Plan
                         │
                         ▼
                   Task Executor
                         │
              Executes complete plan
              in one coordinated call
                         │
                         ▼
              Deterministic Self-Check
              ┌──────────┼──────────┐
              │          │          │
              ▼          ▼          ▼
          Completeness  Missing    Malformed
             Check      Tasks      Output Check
                         │
                         ▼
                   Document Tool
              ┌──────────┼──────────┐
              │          │          │
              ▼          ▼          ▼
           Headings     Lists      Tables
              │          │          │
              └──────────┼──────────┘
                         │
                         ▼
              Professional .docx File
                         │
                         ▼
                Downloadable Document
```

---

## Autonomous Agent Workflow

### 1. Request Validation

The API accepts:

```json
{
  "request": "Create a professional project plan for launching an AI-powered customer support chatbot within 8 weeks."
}
```

Pydantic validates the request before the autonomous workflow begins.

Very short or invalid requests are rejected before reaching the LLM.

---

### 2. Autonomous Planning

The Planner Agent analyzes the request and independently determines:

* The appropriate document type
* The main objective
* Missing information
* Reasonable assumptions
* The major tasks required to complete the request

Example generated plan:

```json
{
  "document_type": "Professional Project Plan",
  "objective": "Create an 8-week launch plan for an AI-powered customer support chatbot.",
  "missing_information": [
    "Budget",
    "Team size",
    "Existing technology stack"
  ],
  "assumptions": [
    "A small cross-functional team is available",
    "Existing cloud infrastructure can be used"
  ],
  "tasks": [
    {
      "step_id": 1,
      "title": "Define project scope and success criteria"
    },
    {
      "step_id": 2,
      "title": "Design the implementation timeline and milestones"
    },
    {
      "step_id": 3,
      "title": "Define technical requirements and resource needs"
    },
    {
      "step_id": 4,
      "title": "Analyze risks and mitigation strategies"
    }
  ]
}
```

The planner is capability-aware and does not generate tasks that require actions the system cannot perform.

For example, it avoids tasks such as:

* Schedule a meeting
* Interview stakeholders
* Contact the client
* Obtain approval

Instead, it creates executable tasks such as:

* Analyze likely business requirements
* Build a cost and resource model
* Design an implementation roadmap
* Evaluate risks and success metrics

---

### 3. Batched Task Execution

The Task Executor receives the complete agent-generated plan and executes all tasks in one coordinated LLM call.

The original implementation executed every task using a separate LLM request. Although this provided fine-grained execution, it created significant latency and unnecessary model usage.

The optimized workflow preserves autonomous planning while batching execution:

```text
Before:

1 Planner Call
+ 4–7 Executor Calls
+ Additional Processing
= Approximately 7–10 LLM Calls


After:

1 Planner Call
+ 1 Batched Executor Call
= 2 LLM Calls During Normal Execution
```

This significantly improves speed while preserving dynamic planning and multi-step reasoning.

---

### 4. Reflection and Self-Check

After execution, a deterministic reflection layer checks the generated output.

The self-check validates:

* Output is not empty or too short
* Every planned task appears in the execution result
* The plan contains a valid objective
* Obvious malformed numeric values are detected
* The execution output is complete enough for document generation

Example:

```json
{
  "passed": true,
  "score": 10,
  "issues": []
}
```

The self-check is deterministic and does not require another LLM call, which keeps the successful workflow fast.

---

### 5. Word Document Generation

The Document Tool converts the final execution output into a professional Microsoft Word document.

It supports:

* Document titles
* Heading levels
* Numbered sections
* Bullet lists
* Numbered lists
* Bold and italic formatting
* Markdown table parsing
* Real Microsoft Word tables
* Multi-line table cells
* Professional margins and typography
* Removal of internal agent execution messages

The final document is saved inside:

```text
generated/
```

and can be downloaded using:

```text
GET /documents/{document_id}
```

---

## Technology Stack

| Technology      | Purpose                                  |
| --------------- | ---------------------------------------- |
| Python          | Core application language                |
| FastAPI         | REST API framework                       |
| Pydantic        | Request and structured output validation |
| LangChain       | LLM integration and structured output    |
| OpenRouter      | LLM API provider                         |
| NVIDIA Nemotron | Free-tier language model                 |
| python-docx     | Microsoft Word document generation       |
| Uvicorn         | ASGI server                              |
| python-dotenv   | Environment variable management          |

---

## Project Structure

```text
autonomous-document-agent/
│
├── app/
│   ├── main.py
│   │
│   ├── agents/
│   │   ├── planner.py
│   │   ├── executor.py
│   │   └── reflector.py
│   │
│   ├── core/
│   │   └── llm.py
│   │
│   ├── schemas/
│   │   └── agent.py
│   │
│   ├── services/
│   │   └── agent_service.py
│   │
│   └── tools/
│       └── document_tool.py
│
├── generated/
│
├── .env
├── requirements.txt
└── README.md
```

---

## Component Responsibilities

### `main.py`

Handles HTTP concerns only:

* FastAPI application configuration
* `POST /agent`
* Document download endpoint
* HTTP error responses

### `PlannerAgent`

Responsible for:

* Request understanding
* Document-type selection
* Missing-information detection
* Assumption generation
* Dynamic task planning
* Plan validation
* Retry and fallback behavior

### `TaskExecutor`

Responsible for:

* Receiving the generated plan
* Executing all tasks in one coordinated pass
* Producing structured content for the final document
* Output validation
* Retry behavior

### `ReflectorAgent`

Responsible for:

* Deterministic quality checks
* Task-completeness validation
* Malformed-output detection
* Quality scoring

### `DocumentTool`

Responsible for:

* Creating the `.docx` file
* Applying professional formatting
* Converting Markdown tables into Word tables
* Formatting headings and lists
* Removing internal execution messages

### `AgentService`

Orchestrates the complete workflow:

```text
Plan
→ Execute
→ Self-check
→ Generate document
→ Return response
```

---

## Setup Instructions

### 1. Clone or open the project

```bash
cd autonomous-document-agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Linux or macOS:

```bash
source venv/bin/activate
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
OPEN_ROUTER_API_KEY=your_openrouter_api_key
```

### 5. Start the API

```bash
python -m uvicorn app.main:app --reload
```

### 6. Open Swagger UI

```text
http://127.0.0.1:8000/docs
```

---

## API Endpoints

### Health Check

```http
GET /
```

Example response:

```json
{
  "name": "Autonomous Document Agent",
  "status": "running"
}
```

---

### Run Autonomous Agent

```http
POST /agent
```

Request:

```json
{
  "request": "Create a professional project plan for launching an AI-powered customer support chatbot within 8 weeks."
}
```

Example response structure:

```json
{
  "success": true,
  "message": "Autonomous workflow completed successfully.",
  "plan": {
    "document_type": "Professional Project Plan",
    "objective": "Create an 8-week chatbot launch plan.",
    "missing_information": [],
    "assumptions": [],
    "tasks": []
  },
  "execution_output": "...",
  "reflection": {
    "passed": true,
    "score": 10,
    "issues": []
  },
  "document_id": "a8c41e2f",
  "document_url": "/documents/a8c41e2f"
}
```

---

### Download Generated Document

```http
GET /documents/{document_id}
```

Example:

```text
GET /documents/a8c41e2f
```

The endpoint returns the generated Microsoft Word document.

---

## Test Case 1: Standard Business Request

```json
{
  "request": "Create a professional project plan for launching an AI-powered customer support chatbot within 8 weeks."
}
```

Expected autonomous behavior:

* Select a project-plan document type
* Define the 8-week objective
* Identify missing project context
* Make reasonable assumptions
* Generate project-specific execution tasks
* Develop timeline, resources, risks, and metrics
* Generate a professional Word project plan

---

## Test Case 2: Complex and Ambiguous Request

```json
{
  "request": "We want to improve employee onboarding using AI. Create a detailed proposal for management. We are a growing software company, but I don't know the budget, team size, implementation timeline, or exact technology stack. Make reasonable assumptions, decide what should be included, identify risks, and produce a professional proposal."
}
```

This request intentionally contains missing information.

The agent autonomously identifies missing inputs such as:

* Budget
* Team size
* Implementation timeline
* Technology stack

It then creates reasonable assumptions and generates a proposal-specific execution plan covering areas such as:

* Business objectives and success criteria
* Cost and resource modeling
* AI solution architecture
* Implementation roadmap
* Risk analysis
* KPI definition
* Management recommendation

This demonstrates that the task list is dynamically generated rather than hardcoded.

---

## Mandatory Engineering Improvement: Retry and Fallback Logic

LLM APIs and structured model outputs can be unreliable, especially when using free-tier models.

To improve reliability, the system implements validation, retry, and fallback behavior.

### Planner Recovery Flow

```text
Generate Plan
     │
     ▼
Validate Plan
     │
     ├── Valid ──────────────► Continue
     │
     └── Invalid
             │
             ▼
       Retry Once With
       Corrective Feedback
             │
             ▼
         Validate Again
             │
             ├── Valid ──────► Continue
             │
             └── Invalid
                     │
                     ▼
             Deterministic
              Fallback Plan
```

The planner validates:

* Document type is present
* Objective is present
* Task count is between 3 and 5
* Task IDs are sequential

If the first attempt fails, the validation error is included as corrective feedback in the retry prompt.

If both attempts fail, a safe deterministic fallback plan allows the workflow to continue.

### Executor Recovery Flow

The executor:

1. Executes the generated plan.
2. Validates the output.
3. Retries once if execution fails or returns invalid output.
4. Returns a clear error if both attempts fail.

The executor does not create a fake deterministic document when the LLM is unavailable because that could produce misleading or low-quality output.

---

## Why This Improvement Was Chosen

Autonomous agents depend on probabilistic model outputs and external model APIs.

Possible failures include:

* Invalid structured output
* Empty responses
* Incorrect task counts
* Non-sequential task IDs
* Temporary provider failures
* Very short execution results

Without recovery logic, one temporary failure could terminate the complete workflow.

Retry and fallback logic improves:

* Reliability
* Fault tolerance
* User experience
* Production readiness

The normal successful workflow remains fast because retries only occur when validation or execution fails.

---

## Debugging Insight

### Problem

The initial architecture executed every planner-generated task using a separate LLM call.

For a plan containing six tasks, the workflow required:

```text
1 Planner Call
+ 6 Executor Calls
+ Additional Processing
```

This caused:

* High latency
* Excessive model usage
* Slow API responses
* Risk during a live demonstration

### Root Cause

The system incorrectly assumed that autonomous multi-step execution required one LLM API request per task.

However, autonomous behavior comes from the system dynamically deciding what work must be performed. It does not require a separate network request for every task.

### Solution

The architecture was changed to:

```text
1 Planner Call
        ↓
Dynamic Task Plan
        ↓
1 Batched Executor Call
        ↓
All Tasks Executed Together
```

The planner still dynamically creates the execution plan, but the executor performs the complete plan in one coordinated call.

### Result

The normal workflow was reduced to:

```text
2 LLM calls
```

while preserving:

* Autonomous planning
* Dynamic TODO generation
* Multi-step reasoning
* Request-specific execution

This significantly improved performance and made the system more suitable for real-time API usage.

---

## Engineering Tradeoff: Autonomous Planning vs Deterministic Workflows

A fully deterministic workflow would be faster and more predictable, but it would require predefined steps for every document type.

For example:

```text
Project Plan
→ Always execute fixed project-plan steps

Business Proposal
→ Always execute fixed proposal steps
```

This approach would not demonstrate genuine autonomous planning.

A fully autonomous system, however, could generate unpredictable tasks or attempt actions outside the system's capabilities.

The project therefore uses a hybrid architecture.

### Autonomous Components

The LLM dynamically decides:

* Document type
* Objective
* Missing information
* Assumptions
* Required tasks
* Request-specific content

### Deterministic Components

Python controls:

* Request validation
* Task-count validation
* Capability boundaries
* Retry limits
* Self-checking
* DOCX formatting
* File storage
* API responses

The design provides:

```text
Autonomy
   +
Predictability
   +
Performance
   +
Reliability
```

The planner decides what work is required, while the system controls how execution is validated and how the final artifact is generated.

---

## Key Design Decisions

### Single-Agent Pipeline Instead of Multi-Agent Architecture

A multi-agent system could use separate research, writing, review, and formatting agents.

For this project, a focused pipeline was chosen because it provides:

* Lower latency
* Simpler debugging
* Fewer LLM calls
* Easier testing
* Clearer architecture
* Better fit for the development time constraint

The architecture remains modular enough to introduce specialized agents later.

---

### Batched Execution Instead of One LLM Call Per Task

The generated task list remains dynamic, but all tasks are executed in one coordinated model request.

This preserves autonomy while reducing latency and API usage.

---

### Deterministic Reflection Instead of LLM-Based Reflection

An additional LLM reflection call would increase latency.

The current self-check performs fast deterministic checks for:

* Missing task outputs
* Short content
* Missing objectives
* Malformed values

An LLM-based repair stage could be added later only when a critical issue is detected.

---

### Deterministic DOCX Generation

The LLM generates content, but Python controls the final Word document structure.

This provides consistent formatting and avoids relying on the model to directly generate binary document files.

---

## Current Limitations

* No external web research is performed
* No real stakeholder communication is performed
* No external company systems are accessed
* Quality depends partly on the selected LLM
* Deterministic reflection detects structural issues but does not deeply fact-check every claim
* Generated assumptions should be reviewed before real business use

---

## Future Improvements

Possible extensions include:

* Web search and research tools
* Retrieval-Augmented Generation using company documents
* Conversation memory
* LLM-based repair only when self-check fails
* Streaming execution progress
* Persistent workflow history
* User-configurable document templates
* PDF generation
* Cloud file storage
* Authentication and user accounts
* Background job processing for long requests
* Additional specialized tools
* Multi-agent execution for complex enterprise workflows

---

## Summary

The Autonomous Document Agent demonstrates an end-to-end autonomous AI workflow:

```text
Natural Language Request
        ↓
Autonomous Planning
        ↓
Missing Information Detection
        ↓
Reasonable Assumptions
        ↓
Dynamic TODO Generation
        ↓
Multi-Step Execution
        ↓
Quality Self-Check
        ↓
Professional Word Generation
        ↓
Downloadable Final Document
```

The project combines LLM-driven autonomy with deterministic software engineering controls to create a system that is dynamic, reliable, explainable, and efficient.
