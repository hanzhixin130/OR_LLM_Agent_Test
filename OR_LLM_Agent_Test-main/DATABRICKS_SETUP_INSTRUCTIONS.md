# Databricks API Key Setup Instructions

## Problem
Your local .env file cannot be accessed by Databricks. You need to set the API key in Databricks.

## Quick Solution: Direct Setup (For Testing)

Add this as the **FIRST CELL** in your Databricks notebook:

```python
# COMMAND ----------
import os

# Set API keys directly
os.environ['OPENAI_API_KEY'] = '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'
os.environ['OPENAI_API_BASE'] = 'https://openrouter.ai/api/v1'

print("✓ API keys configured")
```

Then continue with the rest of your notebook cells.

---

## Secure Solution: Databricks Secrets (Recommended)

### Step 1: Install Databricks CLI (One-time setup)

On your local machine:

```powershell
pip install databricks-cli
```

### Step 2: Configure Databricks CLI

```powershell
databricks configure --token
```

You'll be prompted for:
- **Databricks Host**: Your Databricks workspace URL (e.g., `https://your-workspace.cloud.databricks.com`)
- **Token**: Generate from Databricks UI → User Settings → Access Tokens

### Step 3: Create Secret Scope

```powershell
databricks secrets create-scope --scope or-llm-secrets
```

### Step 4: Add Your API Keys

```powershell
databricks secrets put --scope or-llm-secrets --key openai-api-key
# This opens an editor - paste your API key, save and close

databricks secrets put --scope or-llm-secrets --key openai-api-base
# Paste: https://openrouter.ai/api/v1
```

### Step 5: Update databricks_llm_example.py

Change line 40 in the setup_environment() function:

```python
# Change this line:
os.environ['OPENAI_API_KEY'] = dbutils.secrets.get(scope="your-secret-scope", key="openai-api-key")

# To this:
os.environ['OPENAI_API_KEY'] = dbutils.secrets.get(scope="or-llm-secrets", key="openai-api-key")
```

And line 41:

```python
# Change this line:
os.environ['OPENAI_API_BASE'] = dbutils.secrets.get(scope="your-secret-scope", key="openai-api-base")

# To this:
os.environ['OPENAI_API_BASE'] = dbutils.secrets.get(scope="or-llm-secrets", key="openai-api-base")
```

### Step 6: Verify in Databricks

In your Databricks notebook:

```python
# COMMAND ----------
# Verify secrets are accessible
print(dbutils.secrets.get(scope="or-llm-secrets", key="openai-api-key")[:15] + "...")
```

---

## Which Solution to Use?

- **Quick Testing**: Use Solution 1 (direct setup) - takes 30 seconds
- **Production/Team Use**: Use Solution 2 (secrets) - more secure, no exposed keys

---

## Troubleshooting

**Error: "User not found" (401)**
- Your API key is not set or is invalid in Databricks
- Solution 1 will fix this immediately

**Error: "Secret scope not found"**
- You haven't created the secret scope yet
- Run: `databricks secrets create-scope --scope or-llm-secrets`

**Error: "dbutils not found"**
- You're running locally, not in Databricks
- Use the .env file for local testing
