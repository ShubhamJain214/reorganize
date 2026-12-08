# Multi-Agent File Management System

A Python-based agentic AI system using a **Supervisor-Worker architecture** to automate file and folder management using local LLMs through LM Studio.

## 1. Architecture

The system consists of one Orchestration Agent and three specialized sub-agents.

| Agent | Responsibilities |
|---|---|
| **Orchestration Agent** | Understands user requests, delegates tasks, manages execution flow and evaluates results. |
| **File Explorer Agent** | Lists files/folders, explores directory structures and retrieves file metadata. |
| **File Analyst Agent** | Reads file contents, extracts information and categorizes files based on content. |
| **File Operator Agent** | Creates, moves, copies, renames, deletes and reorganizes files/folders. |

## 2. Workflow

1. User submits a file management request.
2. Orchestration Agent analyzes the request and selects the appropriate sub-agent.
3. Sub-agent receives structured input and executes its task using available tools.
4. Sub-agent returns a structured response.
5. Orchestration Agent evaluates the result and decides the next action.
6. Once completed, the Orchestration Agent returns the final response.

```mermaid
flowchart TD
    A[User Request] --> B[Orchestration Agent]
    B --> C{Select Agent}
    C --> D[File Explorer]
    C --> E[File Analyst]
    C --> F[File Operator]
    D --> G[Structured Result]
    E --> G
    F --> G
    G --> B
    B --> H{Task Complete?}
    H -->|No| C
    H -->|Yes| I[Final Response]
```

## 3. Tools

| Agent | Available Tools |
|---|---|
| Explorer | `list_files`, `file_exists`, `get_file_info` |
| Analyst | `read_file`, content extraction and analysis |
| Operator | `create_folder`, `move_file`, `cut_file`, `paste_file`, `copy_file`, `rename_file`, `delete_file`, `copy_foder`, `move_folder`|

A shared `run_agent()` function handles model invocation, prompts, tool calling, structured schemas and execution limits for all agents.

## 4. Project Structure

```text
reorganize/
│
├── main.py
├── agents.py
├── subagents.py
├── tools.py
├── config.py
├── requirements.txt
└── README.md
```

## 5. Local Setup (LM Studio)

**Prerequisites:** Python 3.10+, LM Studio and a compatible local LLM.

### Step 1: Clone Repository

```bash
git clone <repository-url>
cd reorganize
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure LM Studio

1. Download a compatible instruction-tuned model.
2. Load the model in LM Studio.
3. Open the Developer tab.
4. Start the local API server.
5. Enable the OpenAI-compatible API.

Default endpoint:

```text
http://localhost:1234/v1
```

### Step 5: Configure Environment

Create a `config.py` file:

```env
model=your-model-id
base_url=http://localhost:1234/v1
api_key=lm-studio
```

### Step 6: Run

```bash
python main.py
```

## 6. Key Concepts

- Multi-agent orchestration and delegation.
- Shared agent execution engine.
- Structured input/output schemas.
- Tool/function calling.
- Context and execution history management.
- Local LLM inference using LM Studio.
- Controlled filesystem operations and verification.

## 7. Future Enhancements

- Persistent agent state and recovery.
- Human approval for destructive operations.
- Execution logging and monitoring.
- Additional specialized agents.
- Web-based user interface.

---

**Tech Stack:** Python | Agentic AI | LLMs | LM Studio | Function Calling | Structured Outputs | Multi-Agent Architecture