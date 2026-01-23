# OR-LLM-Agent Project Overview

## Project Description

**OR-LLM-Agent** is an AI-powered system that automatically solves Operations Research (OR) optimization problems using Large Language Models (LLMs) and the Gurobi optimization solver. The system takes natural language problem descriptions, generates mathematical models, creates executable Python code, and solves complex optimization problems with automatic error fixing.

---

## 1. Process Logic & Architecture

### High-Level Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│                   USER INPUT: OR Problem                         │
│              (Natural language description)                      │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   AGENT 1: Mathematical Agent                    │
│  • Analyzes problem description                                  │
│  • Generates mathematical formulation                            │
│  • Defines: Variables, Constraints, Objective Function           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   AGENT 2: Coding Agent                          │
│  • Converts math model to Gurobi Python code                     │
│  • Adds model construction, constraints, objective               │
│  • Configures Gurobi Compute Server connection                   │
│  • Formats output for statistics and variable extraction         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   CODE EXECUTION                                 │
│  • Runs Python code with Gurobi                                  │
│  • Connects to remote Gurobi Compute Server                      │
│  • Captures execution output and solver statistics               │
└────────────────────────┬────────────────────────────────────────┘
                         │
                    Success? ───No──▶ ┌──────────────────────────┐
                         │            │  AGENT 3: Debugging Agent │
                        Yes           │  • Analyzes error message │
                         │            │  • Fixes code issues      │
                         │            │  • Re-executes (up to 5x) │
                         │            └─────────┬─────────────────┘
                         │                      │
                         │                      │
                         └──────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   OUTPUT GENERATION                              │
│  1. optimization_summary.txt - Solver statistics                 │
│  2. decision_variables.txt - Variable values & descriptions      │
│  3. gurobi_code.py - Executable Python code                      │
│  4. main_results.txt - Complete results with all attempts        │
│  5. agent_process_log.txt - Detailed agent thinking process      │
│  6. agent_process_log.json - Machine-readable logs               │
│  7. sensitivity_analysis.py - Template for parameter testing     │
└─────────────────────────────────────────────────────────────────┘
```

### Detailed Process Flow

1. **Problem Input** → User provides natural language OR problem
2. **Mathematical Modeling** → LLM generates mathematical formulation
3. **Code Generation** → LLM converts model to Gurobi Python code
4. **Code Execution** → System runs code with Gurobi Compute Server
5. **Error Handling** → If errors occur, debugging agent fixes code (**default: 5 attempts** with `--debug` flag)
   - **Attempt 1:** Initial code generation and execution
   - **Attempts 2-5:** Error analysis and code fixes by debugging agent
   - Each attempt is logged in `main_results.txt` with error details and code changes
6. **Result Extraction** → Parse solver statistics and decision variables
7. **Output Creation** → Generate comprehensive output files in timestamped folder

---

## 2. Three-Agent Architecture

### Agent 1: Mathematical Agent

**Role:** Problem Understanding & Mathematical Formulation

**Input:** Natural language problem description

**Output:** Mathematical model with:
- Decision variables (what to optimize)
- Objective function (what to maximize/minimize)
- Constraints (restrictions/requirements)
- Parameters (given data)

**Example:**
```
Problem: "Factory produces products A and B. A needs 2 hours labor, B needs 1 hour. 
         100 hours available. A sells for $30, B sells for $40. Maximize revenue."

Mathematical Model:
  Decision Variables:
    x_A = units of product A to produce
    x_B = units of product B to produce
  
  Objective Function:
    Maximize: 30*x_A + 40*x_B
  
  Constraints:
    2*x_A + 1*x_B <= 100  (labor hours)
    x_A, x_B >= 0         (non-negativity)
```

**Technology:** 
- Model: DeepSeek R1 (deepseek/deepseek-r1-0528:free)
- API: OpenRouter (https://openrouter.ai/api/v1)

---

### Agent 2: Coding Agent

**Role:** Code Generation & Gurobi Implementation

**Input:** Mathematical model from Agent 1

**Output:** Complete executable Gurobi Python code

**Key Features:**
- Automatic Gurobi Compute Server configuration
- Structured output format for parsing
- Variable descriptions and comments
- Statistics extraction (runtime, gap, iterations, etc.)

**Code Structure:**
```python
import gurobipy as gp

# 1. Gurobi Compute Server configuration
GUROBI_PARAMS = {
    'CSManager': '172.19.218.14:61080',
    'CSAPIAccessID': 'xxx',
    'CSAPISecret': 'xxx',
    ...
}
env = gp.Env(params=GUROBI_PARAMS)
model = gp.Model('optimization_model', env=env)

# 2. Decision variables
x_A = model.addVar(name='x_A', lb=0)
x_B = model.addVar(name='x_B', lb=0)

# 3. Objective function
model.setObjective(30*x_A + 40*x_B, gp.GRB.MAXIMIZE)

# 4. Constraints
model.addConstr(2*x_A + 1*x_B <= 100, 'labor_constraint')

# 5. Solve
model.optimize()

# 6. Output results (structured format for parsing)
print('\n=== OPTIMIZATION SUMMARY ===')
print(f'Optimal Objective: {model.ObjVal}')
print(f'Runtime: {model.Runtime:.2f} seconds')
...

print('\n=== DECISION VARIABLES ===')
for var in model.getVars():
    if abs(var.X) > 1e-6:
        print(f'{var.VarName} = {var.X:.4f}  # description')
```

**Technology:**
- Model: DeepSeek R1 (deepseek/deepseek-r1-0528:free)
- API: OpenRouter (https://openrouter.ai/api/v1)
- Special Instructions: Gurobi API best practices embedded in prompts

---

### Agent 3: Debugging Agent

**Role:** Error Detection & Code Repair

**Input:** 
- Error message from failed code execution
- Previous code attempt

**Output:** Fixed Python code

**Debugging Capabilities:**
- Syntax error fixes
- Gurobi API usage corrections (e.g., Status checking, variable access)
- Mathematical model adjustments
- Constraint formulation fixes
- Infeasibility resolution

**Iteration Strategy:**
- **Max Attempts:** 5 iterations (default when `enable_debug=True`)
- **Configuration:** Set via `max_attempts` parameter in `async_or_llm_agent()` function
- **Without Debug Mode:** Only 1 attempt (no error fixing)
- **Strategy:** Iterative refinement with error context - each failed attempt provides feedback to next iteration
- **Tracking:** Records all attempts with error messages and code changes in `main_results.txt`

**Common Fixes:**
1. **Gurobi API Errors:**
   - ❌ Wrong: `status_name = gp.GRB.Status[model.Status]`
   - ✅ Right: `if model.Status == gp.GRB.OPTIMAL:`

2. **Variable Access:**
   - ❌ Wrong: `var.x` (lowercase)
   - ✅ Right: `var.X` (uppercase)

3. **Infeasibility:**
   - Analyzes constraint conflicts
   - Suggests model adjustments
   - Recommends parameter changes

**Technology:**
- Model: DeepSeek R1 (deepseek/deepseek-r1-0528:free)
- API: OpenRouter (https://openrouter.ai/api/v1)
- Enhanced prompts with common Gurobi fixes

---

## 3. API Configuration

### Model: DeepSeek R1 (deepseek-r1-0528:free)

**Full Model Name:** `deepseek/deepseek-r1-0528:free`

**API Gateway:** OpenRouter
- **Endpoint:** `https://openrouter.ai/api/v1`
- **Protocol:** OpenAI-compatible API
- **Authentication:** Bearer token (API key)

### Model Characteristics

**Strengths:**
- ✅ **Free tier available** - No usage costs
- ✅ **Reasoning capabilities** - Good at mathematical modeling
- ✅ **Code generation** - Proficient in Python and Gurobi
- ✅ **Long context** - Handles complex problem descriptions
- ✅ **Error correction** - Effective iterative debugging

**Limitations:**
- ⚠️ **Rate limits** - Free tier may have request quotas
- ⚠️ **Response time** - Can be slower than paid models (5-15 seconds per request)
- ⚠️ **Availability** - Free tier subject to capacity constraints
- ⚠️ **API errors** - Occasional "User not found" (401) errors if API key invalid
- ⚠️ **No streaming** - Responses not streamed in real-time

### API Configuration in Code

```python
# Environment variables
OPENAI_API_KEY = "sk-or-v1-xxx..."  # OpenRouter API key
OPENAI_API_BASE = "https://openrouter.ai/api/v1"

# Client initialization
from openai import AsyncOpenAI
import httpx

client = AsyncOpenAI(
    api_key=os.environ.get('OPENAI_API_KEY'),
    base_url=os.environ.get('OPENAI_API_BASE'),
    http_client=httpx.AsyncClient(
        limits=httpx.Limits(max_keepalive_connections=5, max_connections=10),
        timeout=httpx.Timeout(300.0, connect=60.0)
    )
)

# API call
response = await client.chat.completions.create(
    model="deepseek/deepseek-r1-0528:free",
    messages=messages,
    temperature=0.2,
    max_tokens=4096
)
```

### Rate Limiting & Retry Logic

- **Max retries:** 3 attempts per API call
- **Exponential backoff:** 1s → 2s → 4s
- **Error handling:** Catches API errors, authentication issues, timeouts

---

## 4. Gurobi Configuration

### Gurobi Compute Server Setup

**Server Details:**
- **Address:** `172.19.218.14:61080`
- **Connection Type:** Gurobi Compute Server (CSManager API)
- **Authentication:** API Access ID & Secret

### Environment Variables

All Gurobi parameters are configurable via environment variables:

```bash
# Required: Compute Server Connection
GUROBI_CS_MANAGER="172.19.218.14:61080"
GUROBI_CS_API_ACCESS_ID="49f358d8-965a-4edb-bdfe-2f146bf00485"
GUROBI_CS_API_SECRET="41bec68c-92c1-4faf-9c01-7d9ab82fa21f"

# Optional: Solver Configuration
GUROBI_OUTPUT_FLAG="1"           # Enable console output (0=silent, 1=verbose)
GUROBI_THREADS="4"               # Number of threads (0=auto, max cores)
GUROBI_TIME_LIMIT="3600"         # Max solve time in seconds (default: 1 hour)
GUROBI_MIP_GAP="0.01"           # MIP optimality gap (default: 1%)
GUROBI_PRESOLVE="2"             # Presolve aggressiveness (0=off, 1=conservative, 2=aggressive)
GUROBI_METHOD="1"               # Algorithm: -1=auto, 0=primal, 1=dual, 2=barrier
GUROBI_LOG_FILE=""              # Log file path (empty=no log file)
```

### Configuration in Code

```python
# From or_llm_eval_async_resilient.py
GUROBI_PARAMS = {
    'CSManager': os.getenv('GUROBI_CS_MANAGER', '172.19.218.14:61080'),
    'CSAPIAccessID': os.getenv('GUROBI_CS_API_ACCESS_ID', ''),
    'CSAPISecret': os.getenv('GUROBI_CS_API_SECRET', ''),
    'OutputFlag': int(os.getenv('GUROBI_OUTPUT_FLAG', '1')),
    'Threads': int(os.getenv('GUROBI_THREADS', '0')),
    'TimeLimit': int(os.getenv('GUROBI_TIME_LIMIT', '3600')),
    'MIPGap': float(os.getenv('GUROBI_MIP_GAP', '0.01')),
    'Presolve': int(os.getenv('GUROBI_PRESOLVE', '2')),
    'Method': int(os.getenv('GUROBI_METHOD', '-1')),
    'LogFile': os.getenv('GUROBI_LOG_FILE', ''),
}
```

### Gurobi Statistics Extracted

The system automatically captures and reports:

1. **Solution Quality:**
   - Optimal objective value
   - Solution status (OPTIMAL, INFEASIBLE, UNBOUNDED, etc.)
   - MIP gap (for integer programs)

2. **Performance Metrics:**
   - Runtime (seconds)
   - Simplex iterations
   - Node count (for MIP)
   - Barrier iterations (if barrier method used)

3. **Model Statistics:**
   - Number of variables
   - Number of constraints
   - Number of nonzeros
   - Presolve reductions

4. **Solver Information:**
   - Gurobi version
   - License type
   - Compute server address

---

## 5. How to Use

### A. Local Usage (Windows/Mac/Linux)

#### Prerequisites

1. **Python 3.8+** installed
2. **Git** for cloning repository
3. **OpenRouter API Key** (free at https://openrouter.ai)
4. **Gurobi Compute Server** access (or local Gurobi license)

#### Step 1: Clone Repository

```bash
git clone https://github.com/jason-han_fedex/OR_LLM_Agent_JH.git
cd OR_LLM_Agent_JH/OR_LLM_Agent_Test-main
```

#### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

#### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

#### Step 4: Configure Environment

Create `.env` file in project root:

```bash
# API Configuration
OPENAI_API_KEY=sk-or-v1-YOUR_OPENROUTER_API_KEY_HERE
OPENAI_API_BASE=https://openrouter.ai/api/v1

# Gurobi Configuration
GUROBI_CS_MANAGER=172.19.218.14:61080
GUROBI_CS_API_ACCESS_ID=49f358d8-965a-4edb-bdfe-2f146bf00485
GUROBI_CS_API_SECRET=41bec68c-92c1-4faf-9c01-7d9ab82fa21f
```

#### Step 5: Run Evaluation

**Option A: Command-line evaluation with dataset**

```bash
python or_llm_eval_async_resilient.py --model deepseek/deepseek-r1 --debug --math
```

**Parameters:**
- `--model` - Model name (default: `deepseek/deepseek-r1`)
- `--debug` - Enable debugging mode with **5 error-fix attempts** (default: disabled, 1 attempt only)
- `--math` - Generate mathematical model first (recommended)
- `--data_path` - Path to dataset JSON (default: `data/datasets/IndustryOR.json`)

**Note:** Without `--debug` flag, system makes only 1 attempt. With `--debug`, system will automatically try to fix errors up to 5 times.

**Option B: Interactive Python script**

```python
# Run databricks_llm_example.py
python databricks_llm_example.py
```

Or use the function directly:

```python
from databricks_llm_example import run_or_llm_agent, setup_environment

# Setup environment
setup_environment()

# Run agent with custom problem
question = """
A company produces two products, A and B.
Product A requires 2 hours of labor and 1 unit of raw material.
Product B requires 1 hour of labor and 2 units of raw material.
The company has 100 hours of labor and 80 units of raw material available.
Product A sells for $30 and Product B sells for $40.
How many units of each product should be produced to maximize revenue?
"""

success, result, math_model, code, log_folder = run_or_llm_agent(question)

print(f"Success: {success}")
print(f"Optimal Solution: {result}")
print(f"Output folder: {log_folder}")
```

#### Step 6: View Results

Results are saved in timestamped folder: `logs/or_llm_agent_YYYYMMDD_HHMMSS/`

**Output Files:**
1. `optimization_summary.txt` - Solver statistics and attempt summary (shows all 5 attempts if errors occurred)
2. `decision_variables.txt` - Variable values with descriptions
3. `gurobi_code.py` - Complete executable Gurobi code
4. `main_results.txt` - Comprehensive results with **detailed logs for all attempts** (1-5)
5. `agent_process_log.txt` - Detailed agent thinking process for each iteration
6. `agent_process_log.json` - Machine-readable JSON logs
7. `sensitivity_analysis.py` - Template for parameter analysis

**Attempt Tracking:** If errors occurred, `main_results.txt` will show:
- Attempt number (1-5)
- Success/failure status
- Error messages
- Execution output
- Code snippet for each attempt

---

### B. Databricks Usage

#### Prerequisites

1. **Databricks workspace** access
2. **Databricks Repos** or file upload capability
3. **Gurobi license** installed on cluster

#### Step 1: Upload Code to Databricks

**Option A: Using Databricks Repos (Recommended)**

1. Go to Databricks → Repos
2. Click "Add Repo"
3. Enter: `https://github.com/jason-han_fedex/OR_LLM_Agent_JH.git`
4. Code will sync automatically

**Option B: Manual Upload**

1. Upload all `.py` files to Databricks workspace
2. Upload `data/` folder with datasets

#### Step 2: Create Cluster

1. Create cluster with:
   - **Runtime:** 13.3 LTS or higher
   - **Python:** 3.10+
   - **Gurobi:** Install via library or compute server

2. Install packages on cluster:
```bash
%pip install openai anthropic python-dotenv matplotlib numpy scipy gurobipy==11.0.3
```

#### Step 3: Configure API Keys

**Option A: Direct Setup (Testing)**

Add as **FIRST CELL** in notebook:

```python
# COMMAND ----------
import os

os.environ['OPENAI_API_KEY'] = 'sk-or-v1-YOUR_KEY_HERE'
os.environ['OPENAI_API_BASE'] = 'https://openrouter.ai/api/v1'
os.environ['GUROBI_CS_MANAGER'] = '172.19.218.14:61080'
os.environ['GUROBI_CS_API_ACCESS_ID'] = 'YOUR_ID_HERE'
os.environ['GUROBI_CS_API_SECRET'] = 'YOUR_SECRET_HERE'

print("✓ Environment configured")
```

**Option B: Databricks Secrets (Production)**

See `DATABRICKS_SETUP_INSTRUCTIONS.md` for detailed secrets setup.

#### Step 4: Run Evaluation

```python
# COMMAND ----------
from databricks_llm_example import run_or_llm_agent

# Define your OR problem
question = """
Your optimization problem description here...
"""

# Run agent
success, result, math_model, code, log_folder = run_or_llm_agent(question)

# Display results
print(f"Success: {success}")
print(f"Result: {result}")
```

#### Step 5: Access Results

Results are saved in `/dbfs/FileStore/or_llm_logs/` or your configured output directory.

Download files from Databricks:
```python
# COMMAND ----------
# List all output files
dbutils.fs.ls(log_folder)

# Display file content
with open(log_folder + "/optimization_summary.txt", "r") as f:
    print(f.read())
```

---

### C. Batch Evaluation

Process multiple problems from a dataset:

```bash
python or_llm_eval_async_resilient.py \
  --model deepseek/deepseek-r1 \
  --debug \
  --math \
  --data_path data/datasets/IndustryOR.json
```

**Dataset Format (JSONL):**

```json
{"en_question": "Problem description...", "answer": 150.5, "type": "Linear Programming"}
{"en_question": "Problem description...", "answer": 200.0, "type": "Integer Programming"}
...
```

**Batch Script (Bash):**

```bash
#!/bin/bash
./run_eval_batch_agent.sh
```

---

## 6. Troubleshooting

### Common Issues

**1. API Authentication Error (401)**
```
Error: User not found
```
**Solution:**
- Check API key in `.env` file
- Verify key at https://openrouter.ai/keys
- Ensure `OPENAI_API_KEY` and `OPENAI_API_BASE` are set

**2. Gurobi Connection Failed**
```
Error: Unable to connect to Compute Server
```
**Solution:**
- Verify `GUROBI_CS_MANAGER` address
- Check `GUROBI_CS_API_ACCESS_ID` and `GUROBI_CS_API_SECRET`
- Ensure network access to Gurobi server

**3. No Output Files Generated**
```
Files not created after run
```
**Solution:**
- Check for errors in console output
- Verify function completed successfully
- Look for exception traces in logs

**4. Code Execution Errors**
```
TypeError: 'StatusConstClass' object is not subscriptable
```
**Solution:**
- System should auto-fix with debugging agent (up to 5 attempts)
- Check `main_results.txt` for all attempt details
- Manual fix: Use `if model.Status == gp.GRB.OPTIMAL:` instead of subscripting

**5. Out of Memory**
```
MemoryError: Unable to allocate array
```
**Solution:**
- Reduce `GUROBI_THREADS`
- Increase `GUROBI_MIP_GAP` for faster termination
- Set `GUROBI_TIME_LIMIT` to lower value

---

## 7. Project Structure

```
OR_LLM_Agent_Test-main/
├── or_llm_eval_async_resilient.py    # Core async agent engine
├── databricks_llm_example.py          # Databricks-ready implementation
├── databricks_evaluation_notebook.py  # Batch evaluation notebook
├── utils.py                            # Helper utilities
├── requirements.txt                    # Python dependencies
├── .env                                # Environment configuration (local)
├── README.md                           # Project documentation
├── PROJECT_OVERVIEW.md                 # This file
├── GUROBI_CONFIGURATION.md            # Gurobi setup guide
├── DATABRICKS_SETUP_INSTRUCTIONS.md   # Databricks setup guide
├── data/
│   └── datasets/
│       ├── IndustryOR.json            # Industry OR problems
│       ├── BWOR.json                  # Benchmark problems
│       ├── MAMO_ComplexLP.json        # Complex linear programs
│       └── NL4OPT_with_optimal_solution.json
├── logs/                               # Output logs (gitignored)
│   └── or_llm_agent_YYYYMMDD_HHMMSS/
│       ├── optimization_summary.txt
│       ├── decision_variables.txt
│       ├── gurobi_code.py
│       ├── main_results.txt
│       ├── agent_process_log.txt
│       └── agent_process_log.json
└── assets/                             # Documentation assets
```

---

## 8. Performance Metrics

### Typical Execution Times

| Phase | Time Range | Notes |
|-------|-----------|-------|
| Mathematical Modeling | 5-15 seconds | Depends on problem complexity |
| Code Generation | 5-15 seconds | Includes API latency |
| Code Execution | 0.1-30 seconds | Depends on problem size |
| Debugging Iteration | 5-15 seconds | Per attempt (up to 5) |
| **Total (Success)** | **15-60 seconds** | Single-attempt success |
| **Total (with Debug)** | **30-120 seconds** | Multiple iterations |

### Success Rates

Based on testing:
- **Simple LP Problems:** ~95% first-attempt success
- **Complex LP/MIP:** ~70% success within 3 attempts
- **Very Complex Problems:** ~50% success within 5 attempts

---

## 9. Advanced Features

### Sensitivity Analysis

Automatically generated template for parameter sensitivity testing:

```python
# sensitivity_analysis.py (auto-generated)
# Modify parameters and re-run to test sensitivity

# Original parameters
param_labor_hours = 100
param_raw_material = 80

# Run variations
for labor in [80, 100, 120]:
    for material in [60, 80, 100]:
        # Update model and resolve
        ...
```

### Logging & Monitoring

**Structured Logging:**
- Agent thinking process
- Action taken
- Result/error
- Metadata (timestamps, model info)

**Log Formats:**
- `agent_process_log.txt` - Human-readable
- `agent_process_log.json` - Machine-readable

### Attempt Tracking

Records every code generation attempt:
- Attempt number
- Success/failure status
- Error messages
- Code snippet (first 500 chars)
- Execution output

Available in `main_results.txt` for debugging and analysis.

---

## 10. Future Enhancements

**Planned Features:**
- [ ] Support for additional LLM models (Claude, GPT-4, etc.)
- [ ] Web interface for easier problem input
- [ ] Multi-objective optimization
- [ ] Stochastic programming support
- [ ] Automatic constraint relaxation for infeasible problems
- [ ] Cost tracking for API usage
- [ ] Result visualization (charts, graphs)

---

## 11. Credits & References

**Project:** OR-LLM-Agent  
**Repository:** https://github.com/jason-han_fedex/OR_LLM_Agent_JH  
**Model:** DeepSeek R1 (https://openrouter.ai)  
**Solver:** Gurobi Optimization (https://www.gurobi.com)

**Key Technologies:**
- Python 3.8+
- AsyncIO for concurrent processing
- OpenRouter API for LLM access
- Gurobi Compute Server for distributed solving
- Databricks for cloud execution

---

## 12. License & Contact

**License:** Check repository for license details

**Support:**
- GitHub Issues: https://github.com/jason-han_fedex/OR_LLM_Agent_JH/issues
- Documentation: See README.md and setup guides

**Last Updated:** January 2026
