# Gurobi Configuration for OR-LLM-Agent

The OR-LLM-Agent automatically configures Gurobi Compute Server connection when generating optimization code.

## Environment Variables

Configure Gurobi connection by setting these environment variables:

### Required Parameters
```bash
GUROBI_CS_MANAGER="172.19.218.14:61080"          # Compute Server Manager address:port
GUROBI_CS_API_ACCESS_ID="your-access-id"         # API Access ID from Compute Server
GUROBI_CS_API_SECRET="your-api-secret"           # API Secret from Compute Server
```

### Optional Parameters
```bash
GUROBI_CS_APP_NAME="OR_LLM_Agent"                # Application name (default: OR_LLM_Agent)
GUROBI_CS_TLS_INSECURE="0"                       # TLS validation (default: 0)
GUROBI_CS_QUEUE_TIMEOUT="1800"                   # Queue timeout in seconds (default: 1800)
GUROBI_SERVER_TIMEOUT="120"                      # Server timeout in seconds (default: 120)
GUROBI_CS_CLIENT_LOG="3"                         # Client log level (default: 3)
GUROBI_CS_PRIORITY="1"                           # Job priority (default: 1)
GUROBI_OUTPUT_FLAG="1"                           # Show solver output (default: 1)
GUROBI_THREADS="4"                               # Number of threads (default: 4)
GUROBI_MIP_GAP="0.01"                            # MIP optimality gap (default: 0.01)
GUROBI_TIME_LIMIT="3600"                         # Time limit in seconds (default: 3600)
```

## Configuration Methods

### 1. Local Development (.env file)
Add parameters to your `.env` file:
```dotenv
# API Keys
OPENAI_API_KEY="your-openai-key"
OPENAI_API_BASE="https://openrouter.ai/api/v1"

# Gurobi Compute Server
GUROBI_CS_MANAGER="172.19.218.14:61080"
GUROBI_CS_API_ACCESS_ID="49f358d8-965a-4edb-bdfe-2f146bf00485"
GUROBI_CS_API_SECRET="41bec68c-92c1-4faf-9c01-7d9ab82fa21f"
GUROBI_CS_APP_NAME="OR_LLM_Agent"
GUROBI_OUTPUT_FLAG="1"
GUROBI_THREADS="4"
GUROBI_TIME_LIMIT="3600"
```

### 2. Databricks - Direct Assignment
In your first Databricks cell:
```python
import os

# API Keys
os.environ['OPENAI_API_KEY'] = 'your-api-key'
os.environ['OPENAI_API_BASE'] = 'https://openrouter.ai/api/v1'

# Gurobi Compute Server
os.environ['GUROBI_CS_MANAGER'] = '172.19.218.14:61080'
os.environ['GUROBI_CS_API_ACCESS_ID'] = '49f358d8-965a-4edb-bdfe-2f146bf00485'
os.environ['GUROBI_CS_API_SECRET'] = '41bec68c-92c1-4faf-9c01-7d9ab82fa21f'
os.environ['GUROBI_CS_APP_NAME'] = 'OR_LLM_Agent_Databricks'
```

### 3. Databricks - Secrets (Recommended for Production)
```python
import os

# API Keys
os.environ['OPENAI_API_KEY'] = dbutils.secrets.get(scope="or-llm-agent", key="openai-api-key")
os.environ['OPENAI_API_BASE'] = dbutils.secrets.get(scope="or-llm-agent", key="openai-api-base")

# Gurobi Compute Server
os.environ['GUROBI_CS_MANAGER'] = dbutils.secrets.get(scope="gurobi", key="cs-manager")
os.environ['GUROBI_CS_API_ACCESS_ID'] = dbutils.secrets.get(scope="gurobi", key="cs-api-access-id")
os.environ['GUROBI_CS_API_SECRET'] = dbutils.secrets.get(scope="gurobi", key="cs-api-secret")
```

## How It Works

When the OR-LLM-Agent generates Gurobi code, it automatically:

1. **Reads Environment Variables**: Loads Gurobi connection parameters from environment
2. **Injects GUROBI_PARAMS**: Adds parameter dictionary to generated code
3. **Creates Gurobi Environment**: Generated code uses `gp.Env(params=GUROBI_PARAMS)`
4. **Creates Model**: Model initialized with `gp.Model('name', env=env)`

### Example Generated Code
```python
import gurobipy as gp
from gurobipy import GRB

# Gurobi Compute Server connection
GUROBI_PARAMS = {
    'CSManager': '172.19.218.14:61080',
    'CSAPIAccessID': '49f358d8-965a-4edb-bdfe-2f146bf00485',
    'CSAPISecret': '41bec68c-92c1-4faf-9c01-7d9ab82fa21f',
    'CSAppName': 'OR_LLM_Agent',
    'OutputFlag': 1,
    'Threads': 4,
    'TimeLimit': 3600,
}

# Create environment and model
env = gp.Env(params=GUROBI_PARAMS)
model = gp.Model("optimization_problem", env=env)

# ... rest of optimization code ...
```

## Current Default Values

The agent uses these defaults (FedEx Compute Server):
- **CSManager**: `172.19.218.14:61080`
- **CSAPIAccessID**: `49f358d8-965a-4edb-bdfe-2f146bf00485`
- **CSAPISecret**: `41bec68c-92c1-4faf-9c01-7d9ab82fa21f`

Override by setting environment variables before running the agent.

## Troubleshooting

### Connection Errors
```
Gurobi error: Cannot connect to Compute Server
```
**Solution**: Verify CSManager address and port are correct. Check network access.

### Authentication Errors
```
Gurobi error: Invalid API credentials
```
**Solution**: Verify CSAPIAccessID and CSAPISecret are correct. Check if credentials are expired.

### Timeout Errors
```
Code execution timeout (60 seconds)
```
**Solution**: Increase `GUROBI_TIME_LIMIT` or check if model is too complex.

## Security Notes

- **Never commit** `.env` files with real credentials to version control
- Use **Databricks Secrets** for production deployments
- Rotate API credentials regularly
- Restrict Compute Server access to authorized IPs

## More Information

- Gurobi Compute Server Docs: https://www.gurobi.com/documentation/
- OR-LLM-Agent README: [README.md](README.md)
- Databricks Setup: [DATABRICKS_SETUP_INSTRUCTIONS.md](DATABRICKS_SETUP_INSTRUCTIONS.md)
