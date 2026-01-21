# Databricks Migration Guide for OR-LLM-Agent

## Prerequisites
1. **Databricks Account**: Sign up at https://databricks.com/
2. **Gurobi License**: Academic licenses are free at https://www.gurobi.com/academia/academic-program-and-licenses/
3. **Databricks CLI** (optional): `pip install databricks-cli`

## Step 1: Set up Databricks Workspace

### 1.1 Create a Databricks Workspace
- Go to https://databricks.com/ and create an account
- Create a new workspace

### 1.2 Create a Cluster with Gurobi
1. In your Databricks workspace, go to "Compute" → "Create Cluster"
2. Configure the cluster:
   - **Cluster name**: `or-llm-cluster`
   - **Policy**: Unrestricted (or create a custom policy)
   - **Databricks Runtime Version**: 14.3 LTS ML (includes Python 3.10+)
   - **Node type**: Choose based on your needs (e.g., i3.xlarge for CPU workloads)
   - **Workers**: 1-4 workers depending on your needs

3. **Install Gurobi on the cluster**:
   - Go to your cluster → "Libraries" tab
   - Click "Install new"
   - Choose "PyPI" and install:
     - `gurobipy==11.0.3`
     - All other packages from your `requirements.txt`

### 1.3 Set up Gurobi License
You have two options:

**Option A: Use Gurobi Cloud License**
```bash
# In a Databricks notebook cell:
%sh
wget https://packages.gurobi.com/11.0.3/gurobi_server-linux64.tar.gz
tar -xzf gurobi_server-linux64.tar.gz
cd gurobi_server-linux64
sudo ./install.sh
```

**Option B: Use Academic License**
1. Get your license from https://www.gurobi.com/academia/academic-program-and-licenses/
2. Upload the license file to Databricks DBFS
3. Set environment variables in cluster configuration

## Step 2: Upload Code to Databricks

### 2.1 Create a Databricks Repo
1. In Databricks workspace: "Workspace" → "Create" → "Repo"
2. Connect to your GitHub repository:
   - Repository URL: `https://github.com/jason-han_fedex/OR_LLM_Agent_JH.git`
   - Branch: `main`

### 2.2 Upload Data Files
Since your data files are large, upload them to DBFS:

```python
# In a Databricks notebook:
# Upload datasets
dbutils.fs.cp("file:/Workspace/Repos/jason-han_fedex/OR_LLM_Agent_JH/data/datasets/", "dbfs:/FileStore/or_llm_data/", recurse=True)

# Upload other data files
dbutils.fs.cp("file:/Workspace/Repos/jason-han_fedex/OR_LLM_Agent_JH/data/", "dbfs:/FileStore/or_llm_data/", recurse=True)
```

## Step 3: Modify Code for Databricks

### 3.1 Create Environment Setup Notebook

Create a new notebook called `00_setup.py`:

```python
# Databricks notebook source
%pip install -r requirements.txt

# Set up environment variables
import os
os.environ['OPENAI_API_KEY'] = dbutils.secrets.get(scope="your-secret-scope", key="openai-api-key")
os.environ['ANTHROPIC_API_KEY'] = dbutils.secrets.get(scope="your-secret-scope", key="anthropic-api-key")

# Verify installations
import gurobipy
print(f"Gurobi version: {gurobipy.gurobi.version()}")

import openai
import anthropic
print("All packages installed successfully!")
```

### 3.2 Modify the Main Evaluation Script

Create `databricks_or_llm_eval.py`:

```python
# Databricks-compatible version of or_llm_eval_async_resilient.py
import sys
import os
sys.path.append('/Workspace/Repos/jason-han_fedex/OR_LLM_Agent_JH')

# Import your existing modules
from or_llm_eval_async_resilient import *
import json

def run_evaluation_on_databricks(model_name="o3-mini", dataset_path="dbfs:/FileStore/or_llm_data/datasets/IndustryOR.json", use_math=True, enable_debug=True):
    """
    Run evaluation on Databricks with proper path handling
    """
    
    # Load dataset from DBFS
    with open(dataset_path.replace("dbfs:", "/dbfs"), 'r', encoding='utf-8') as f:
        dataset = json.load(f)
    
    results = []
    
    for i, item in enumerate(dataset[:5]):  # Test with first 5 items
        question = item['question']
        expected_answer = item['answer']
        
        print(f"Processing case {i+1}: {question[:100]}...")
        
        try:
            # Run your existing async function
            success, result, math_model, executed_content = asyncio.run(
                async_or_llm_agent(
                    question, 
                    model_name=model_name,
                    use_math_model=use_math,
                    enable_debug=enable_debug
                )
            )
            
            results.append({
                'question': question,
                'expected': expected_answer,
                'result': result,
                'success': success,
                'math_model': math_model,
                'executed_content': executed_content
            })
            
        except Exception as e:
            print(f"Error processing case {i+1}: {str(e)}")
            results.append({
                'question': question,
                'expected': expected_answer,
                'error': str(e)
            })
    
    # Save results to DBFS
    output_path = f"/dbfs/FileStore/or_llm_results/{model_name}_results.json"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"Results saved to {output_path}")
    return results

if __name__ == "__main__":
    # Run evaluation
    results = run_evaluation_on_databricks(
        model_name="o3-mini",
        dataset_path="dbfs:/FileStore/or_llm_data/datasets/IndustryOR.json"
    )
    
    # Display summary
    successful = sum(1 for r in results if r.get('success', False))
    print(f"Processed {len(results)} cases, {successful} successful")
```

## Step 4: Set up Databricks Jobs

### 4.1 Create a Job
1. In Databricks: "Workflows" → "Create Job"
2. Configure:
   - **Job name**: `OR_LLM_Evaluation`
   - **Task name**: `Setup_and_Run`
   - **Type**: Notebook
   - **Source**: Workspace
   - **Path**: `/Workspace/Repos/jason-han_fedex/OR_LLM_Agent_JH/databricks_or_llm_eval`
   - **Cluster**: Select your cluster with Gurobi

### 4.2 Add Parameters (Optional)
You can parameterize your job:
```python
# In notebook parameters
model_name = dbutils.widgets.get("model_name") or "o3-mini"
dataset = dbutils.widgets.get("dataset") or "IndustryOR.json"
```

## Step 5: Run and Monitor

### 5.1 Run the Job
- Click "Run now" on your job
- Monitor progress in the "Job runs" tab

### 5.2 View Results
```python
# In a notebook to view results:
results_df = spark.read.json("dbfs:/FileStore/or_llm_results/o3-mini_results.json")
display(results_df)
```

## Alternative: Use Databricks Notebooks Directly

For interactive development:

1. Create a notebook in your repo folder
2. Run cells step by step
3. Use `%run` to execute other notebooks
4. Use Databricks' built-in visualization tools

## Cost Optimization Tips

1. **Use Spot Instances**: Configure cluster to use spot instances for cost savings
2. **Auto-termination**: Set cluster to terminate after 30 minutes of inactivity
3. **Job Scheduling**: Schedule jobs during off-peak hours
4. **Cluster Sizing**: Start with smaller instances and scale up as needed

## Troubleshooting

### Common Issues:
1. **Gurobi License**: Ensure license is properly configured
2. **Memory Issues**: Increase cluster memory for large datasets
3. **Timeout Issues**: Increase job timeout settings
4. **Package Conflicts**: Use Databricks Runtime ML which includes most ML packages

### Debug Commands:
```python
# Check Gurobi installation
import gurobipy as gp
print(gp.gurobi.version())

# Check available memory
import psutil
print(f"Available memory: {psutil.virtual_memory().available / 1024 / 1024:.2f} MB")

# List DBFS files
dbutils.fs.ls("dbfs:/FileStore/or_llm_data/")
```</content>
<parameter name="filePath">C:\Users\5098171\OneDrive - MyFedEx\Projects DW\GEN AI\OR_LLM_Agent_JH\OR_LLM_Agent_JH-main\Databricks_Migration_Guide.md