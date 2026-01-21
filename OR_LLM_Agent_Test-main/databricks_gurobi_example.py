# Databricks notebook source

"""
OR-LLM-Agent Evaluation on Databricks with Gurobi Compute Server
This notebook runs both Gurobi optimization and OR-LLM-Agent evaluation
"""

# COMMAND ----------

# Install required packages
%pip install openai anthropic python-dotenv httpx gurobipy==11.0.3

# COMMAND ----------

import gurobipy as gp
from gurobipy import GRB
import os
import sys
import json
import asyncio
from datetime import datetime

# COMMAND ----------

# Environment setup for Databricks
def setup_environment():
    """
    Set up environment variables for API access
    Use Databricks secrets for production (recommended)
    """
    try:
        # Option 1: Use Databricks secrets (recommended for production)
        os.environ['OPENAI_API_KEY'] = dbutils.secrets.get(scope="your-secret-scope", key="openai-api-key")
        os.environ['OPENAI_API_BASE'] = dbutils.secrets.get(scope="your-secret-scope", key="openai-api-base")
        print("API keys loaded from Databricks secrets")
    except:
        # Option 2: Manual setup (for testing only - remove in production)
        os.environ['OPENAI_API_KEY'] = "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"
        os.environ['OPENAI_API_BASE'] = "https://openrouter.ai/api/v1"
        print("Warning: Using hardcoded API keys. Configure Databricks secrets for production.")

setup_environment()

# COMMAND ----------

# Gurobi Compute Server connection parameters
GUROBI_CONNECTION_PARAMS = {
    # Compute Server connection
    "CSManager": "172.19.218.14:61080",
    "CSAPIAccessID": "49f358d8-965a-4edb-bdfe-2f146bf00485",
    "CSAPISecret": "41bec68c-92c1-4faf-9c01-7d9ab82fa21f",
    'CSAppName': 'cf_branch_NRI_fleet_assignment_model_run',
    'CSTLSInsecure': 0,
    'CSQueueTimeout': 30*60,
    'ServerTimeout': 120,
    'CSClientLog': 3,
    'CSPriority': 1,
    # Optimization parameters
    'LogFile': '/dbfs/FileStore/JH_folder/GenAI/OR_LLM_AGENT_TEST/gurobi.log',
    'OutputFlag': 1,
    'Threads': 4,
    'MIPGap': 0.01,
    'TimeLimit': 3600,
    'Presolve': 2,
    'Heuristics': 0.8
}

# Output directory path (DBFS)
OUTPUT_DIR = "dbfs:/FileStore/JH_folder/GenAI/OR_LLM_AGENT_TEST/"
OUTPUT_DIR_LOCAL = "/dbfs/FileStore/JH_folder/GenAI/OR_LLM_AGENT_TEST/"

# COMMAND ----------

# COMMAND ----------

# Create output directory
def create_output_directory():
    """Create output directory in DBFS"""
    try:
        dbutils.fs.mkdirs(OUTPUT_DIR)
        print(f"✓ Output directory created or already exists: {OUTPUT_DIR}")
        return True
    except Exception as e:
        print(f"✗ Warning: Could not create output directory: {e}")
        return False

create_output_directory()

# COMMAND ----------

def run_gurobi_optimization():
    """
    Run a simple optimization problem using Gurobi Compute Server
    This demonstrates connecting to the remote Gurobi server with the provided parameters
    """
    print("\n" + "="*60)
    print("GUROBI OPTIMIZATION TEST")
    print("="*60)

    try:
        # Create environment with Compute Server parameters
        print("Connecting to Gurobi Compute Server...")
        env = gp.Env(params=GUROBI_CONNECTION_PARAMS)
        print("✓ Successfully connected to Gurobi Compute Server")

        # Create model
        model = gp.Model("databricks_gurobi_example", env=env)

        # Example: Simple linear programming problem
        # Maximize: 3x + 4y
        # Subject to: x + 2y <= 14
        #             3x - y >= 0
        #             x, y >= 0

        print("\nBuilding optimization model...")
        # Decision variables
        x = model.addVar(name="x", vtype=GRB.CONTINUOUS, lb=0)
        y = model.addVar(name="y", vtype=GRB.CONTINUOUS, lb=0)

        # Objective function
        model.setObjective(3*x + 4*y, GRB.MAXIMIZE)

        # Constraints
        model.addConstr(x + 2*y <= 14, "constraint1")
        model.addConstr(3*x - y >= 0, "constraint2")

        print("✓ Model built successfully")

        # Solve the model
        print("\nSolving optimization problem...")
        model.optimize()

        # Prepare results
        results = []
        results.append("="*60)
        results.append("GUROBI OPTIMIZATION RESULTS")
        results.append("="*60)
        results.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        results.append("")

        # Check solution status
        if model.status == GRB.OPTIMAL:
            results.append("✓ Optimal solution found!")
            results.append("")
            results.append("Decision Variables:")
            results.append(f"  x = {x.X:.4f}")
            results.append(f"  y = {y.X:.4f}")
            results.append("")
            results.append(f"Objective Value: {model.ObjVal:.4f}")
            results.append("")
            results.append("Constraints:")
            results.append(f"  x + 2y = {x.X + 2*y.X:.4f} <= 14")
            results.append(f"  3x - y = {3*x.X - y.X:.4f} >= 0")
        else:
            results.append(f"✗ Optimization failed with status: {model.status}")

        results.append("="*60)

        # Print to console
        print("\n" + "\n".join(results))

        # Save to file in Databricks FileStore
        output_file = OUTPUT_DIR_LOCAL + "gurobi_results.txt"
        try:
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            with open(output_file, "w") as f:
                f.write("\n".join(results))
            print(f"\n✓ Results saved to: {OUTPUT_DIR}gurobi_results.txt")
        except Exception as e:
            print(f"✗ Warning: Could not save results to file: {e}")

        # Clean up
        model.dispose()
        env.dispose()

        return model.status == GRB.OPTIMAL

    except gp.GurobiError as e:
        error_msg = f"✗ Gurobi error: {e}"
        print(error_msg)
        # Save error to file
        try:
            with open(OUTPUT_DIR_LOCAL + "gurobi_error.txt", "w") as f:
                f.write(error_msg)
        except:
            pass
        return False
    except Exception as e:
        error_msg = f"✗ Error: {e}"
        print(error_msg)
        # Save error to file
        try:
            with open(OUTPUT_DIR_LOCAL + "gurobi_error.txt", "w") as f:
                f.write(error_msg)
        except:
            pass
        return False

# COMMAND ----------

# COMMAND ----------

def run_or_llm_agent():
    """
    Run the OR-LLM-Agent evaluation using async_or_llm_agent function
    This runs directly in the Databricks environment
    """
    print("\n" + "="*60)
    print("OR-LLM-AGENT EVALUATION")
    print("="*60)

    try:
        # Add project path to sys.path if using Databricks Repos
        project_path = '/Workspace/Repos/jason-han_fedex/OR_LLM_Agent_JH/OR_LLM_Agent_Test-main'
        if os.path.exists(project_path) and project_path not in sys.path:
            sys.path.insert(0, project_path)
            print(f"✓ Added project path: {project_path}")
        elif os.getcwd() not in sys.path:
            sys.path.insert(0, os.getcwd())
            print(f"✓ Added current directory to path: {os.getcwd()}")

        # Import the OR-LLM-Agent module
        from or_llm_eval_async_resilient import async_or_llm_agent

        # Test question
        test_question = """
        A factory produces two products, A and B. 
        Product A requires 2 hours of labor and 1 unit of raw material.
        Product B requires 1 hour of labor and 2 units of raw material.
        The factory has 100 hours of labor and 80 units of raw material available.
        Product A sells for $30 and Product B sells for $40.
        How many units of each product should be produced to maximize revenue?
        """

        print(f"\nTest Question: {test_question.strip()[:150]}...")
        print(f"\nModel: deepseek/deepseek-r1-0528:free")
        print("Running evaluation...")

        # Run the agent
        success, result, math_model, executed_content = asyncio.run(
            async_or_llm_agent(
                test_question,
                model_name="deepseek/deepseek-r1-0528:free",
                use_math_model=True,
                enable_debug=True
            )
        )

        # Prepare results
        results = []
        results.append("="*60)
        results.append("OR-LLM-AGENT EVALUATION RESULTS")
        results.append("="*60)
        results.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        results.append(f"Model: deepseek/deepseek-r1-0528:free")
        results.append("")
        results.append(f"Success: {success}")
        results.append("")
        results.append("Result:")
        results.append(str(result))
        results.append("")

        if math_model:
            results.append("Math Model Generated:")
            results.append(str(math_model)[:500] + "..." if len(str(math_model)) > 500 else str(math_model))
            results.append("")

        if executed_content:
            results.append("Executed Code:")
            results.append(str(executed_content)[:500] + "..." if len(str(executed_content)) > 500 else str(executed_content))

        results.append("="*60)

        # Print results
        print("\n" + "\n".join(results))

        # Save output to file
        output_file = OUTPUT_DIR_LOCAL + "or_llm_agent_output.txt"
        try:
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            with open(output_file, "w", encoding='utf-8') as f:
                f.write("\n".join(results))
            print(f"\n✓ Output saved to: {OUTPUT_DIR}or_llm_agent_output.txt")
        except Exception as e:
            print(f"✗ Warning: Could not save output to file: {e}")

        return success

    except ImportError as e:
        error_msg = f"✗ Import error: {e}\nMake sure or_llm_eval_async_resilient.py is available in the workspace."
        print(error_msg)
        try:
            with open(OUTPUT_DIR_LOCAL + "or_llm_agent_error.txt", "w") as f:
                f.write(error_msg)
        except:
            pass
        return False
    except Exception as e:
        error_msg = f"✗ Error running OR-LLM-Agent: {e}"
        print(error_msg)
        import traceback
        traceback.print_exc()
        try:
            with open(OUTPUT_DIR_LOCAL + "or_llm_agent_error.txt", "w") as f:
                f.write(error_msg)
                f.write("\n\n")
                f.write(traceback.format_exc())
        except:
            pass
        return False

# COMMAND ----------

# Run Gurobi optimization test
print("Starting Databricks OR-LLM-Agent with Gurobi Compute Server...")
print(f"Output directory: {OUTPUT_DIR}")

gurobi_success = run_gurobi_optimization()

if gurobi_success:
    print("\n✓ Gurobi optimization completed successfully")
else:
    print("\n✗ Gurobi optimization failed")

# COMMAND ----------

# Run OR-LLM-Agent evaluation
agent_success = run_or_llm_agent()

if agent_success:
    print("\n✓ OR-LLM-Agent evaluation completed successfully")
else:
    print("\n✗ OR-LLM-Agent evaluation failed")

# COMMAND ----------

# Summary
print("\n" + "="*60)
print("EXECUTION SUMMARY")
print("="*60)
print(f"Gurobi Optimization: {'✓ Success' if gurobi_success else '✗ Failed'}")
print(f"OR-LLM-Agent Evaluation: {'✓ Success' if agent_success else '✗ Failed'}")
print(f"\nAll results saved to: {OUTPUT_DIR}")
print("="*60)

# COMMAND ----------

# List output files
print("\nGenerated Files:")
try:
    files = dbutils.fs.ls(OUTPUT_DIR)
    for file in files:
        print(f"  - {file.name} ({file.size} bytes)")
except Exception as e:
    print(f"Could not list files: {e}")