# Databricks notebook source

"""
OR-LLM-Agent Evaluation on Databricks with Gurobi Compute Server
This notebook runs both Gurobi optimization and OR-LLM-Agent evaluation
"""

# COMMAND ----------

# Install required packages
%pip install openai anthropic python-dotenv httpx gurobipy==10.0.1 nest-asyncio

# COMMAND ----------

# Fix for Databricks async event loop
import nest_asyncio
nest_asyncio.apply()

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
        # Option 2: Load from .env file (for local testing)
        from dotenv import load_dotenv
        load_dotenv()
        
        openai_key = os.getenv('OPENAI_API_KEY')
        openai_base = os.getenv('OPENAI_API_BASE')
        
        if openai_key and openai_base:
            os.environ['OPENAI_API_KEY'] = openai_key
            os.environ['OPENAI_API_BASE'] = openai_base
            print("API keys loaded from .env file")
        else:
            print("Error: Could not load API keys from secrets or .env file")
            print("Please configure Databricks secrets or create a .env file with OPENAI_API_KEY and OPENAI_API_BASE")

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

def run_or_llm_agent(user_question=None):
    """
    Run the OR-LLM-Agent evaluation using async_or_llm_agent function
    This runs directly in the Databricks environment
    
    Args:
        user_question: Optional custom question. If None, uses default test question.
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

        # Use provided question or default test question
        if user_question is None:
            test_question = """
            A factory produces two products, A and B. 
            Product A requires 2 hours of labor and 1 unit of raw material.
            Product B requires 1 hour of labor and 2 units of raw material.
            The factory has 100 hours of labor and 80 units of raw material available.
            Product A sells for $30 and Product B sells for $40.
            How many units of each product should be produced to maximize revenue?
            """
        else:
            test_question = user_question

        print(f"\nQuestion: {test_question.strip()[:200]}...")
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

        # Print detailed results to console
        print("\n" + "="*70)
        print("OR-LLM-AGENT EVALUATION RESULTS")
        print("="*70)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Model: deepseek/deepseek-r1-0528:free")
        print(f"Success: {success}")
        print(f"Optimal Solution: {result}")
        
        if math_model:
            print("\n" + "="*70)
            print("MATHEMATICAL MODEL (Generated by AI)")
            print("="*70)
            print(str(math_model))
        
        if executed_content:
            print("\n" + "="*70)
            print("GUROBI PYTHON CODE (Generated by AI)")
            print("="*70)
            print(str(executed_content))
            print("="*70)

        # Prepare results for file
        results = []
        results.append("="*60)
        results.append("OR-LLM-AGENT EVALUATION RESULTS")
        results.append("="*60)
        results.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        results.append(f"Model: deepseek/deepseek-r1-0528:free")
        results.append("")
        results.append(f"Success: {success}")
        results.append("")
        results.append("Optimal Solution:")
        results.append(str(result))
        results.append("")

        if math_model:
            results.append("="*60)
            results.append("MATHEMATICAL MODEL:")
            results.append("="*60)
            results.append(str(math_model))
            results.append("")

        if executed_content:
            results.append("="*60)
            results.append("GUROBI PYTHON CODE:")
            results.append("="*60)
            results.append(str(executed_content))
            results.append("")

        results.append("="*60)

        # Save output to file with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = OUTPUT_DIR_LOCAL + f"or_llm_agent_output_{timestamp}.txt"
        try:
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            with open(output_file, "w", encoding='utf-8') as f:
                f.write(f"QUESTION:\n{test_question}\n\n")
                f.write("\n".join(results))
            print(f"\n✓ Full output saved to: {OUTPUT_DIR}or_llm_agent_output_{timestamp}.txt")
        except Exception as e:
            print(f"✗ Warning: Could not save output to file: {e}")

        return success, result, math_model, executed_content

    except ImportError as e:
        error_msg = f"✗ Import error: {e}\nMake sure or_llm_eval_async_resilient.py is available in the workspace."
        print(error_msg)
        try:
            with open(OUTPUT_DIR_LOCAL + "or_llm_agent_error.txt", "w") as f:
                f.write(error_msg)
        except:
            pass
        return False, error_msg, None, ""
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
        return False, error_msg, None, ""

# COMMAND ----------

# Interactive Chat Interface for OR Problems
def solve_or_problem(question):
    """
    Solve a single OR optimization problem using the OR-LLM-Agent
    
    Args:
        question (str): The operations research problem to solve
        
    Returns:
        dict: Results containing success status, solution, math model, and code
        
    Example:
        >>> result = solve_or_problem('''
        ... A company needs to ship products from 3 warehouses to 4 stores.
        ... Warehouse capacities: [100, 150, 120]
        ... Store demands: [80, 90, 70, 100]
        ... Shipping costs matrix:
        ... [[4, 6, 8, 5],
        ...  [5, 7, 6, 9],
        ...  [6, 5, 7, 8]]
        ... Find the minimum cost shipping plan.
        ... ''')
    """
    print("\n" + "🔷"*30)
    print("OR-LLM-AGENT - Interactive Problem Solver")
    print("🔷"*30 + "\n")
    
    success, result, math_model, executed_content = run_or_llm_agent(question)
    
    return {
        'success': success,
        'solution': result,
        'math_model': math_model,
        'gurobi_code': executed_content,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }

# COMMAND ----------

# Run Gurobi optimization test (Optional - for testing Gurobi connection)
print("Starting Databricks OR-LLM-Agent with Gurobi Compute Server...")
print(f"Output directory: {OUTPUT_DIR}")

gurobi_success = run_gurobi_optimization()

if gurobi_success:
    print("\n✓ Gurobi optimization completed successfully")
else:
    print("\n✗ Gurobi optimization failed")

# COMMAND ----------

# OPTION 1: Run with default test question
print("\n" + "="*60)
print("OPTION 1: Testing with Default Question")
print("="*60)

success, result, math_model, executed_content = run_or_llm_agent()

if success:
    print("\n✓ OR-LLM-Agent evaluation completed successfully")
    print(f"\n📊 Solution: {result}")
else:
    print("\n✗ OR-LLM-Agent evaluation failed")

# COMMAND ----------

# OPTION 2: Interactive Chat Interface - Solve Your Own OR Problem
print("\n" + "="*60)
print("OPTION 2: Interactive OR Problem Solver")
print("="*60)
print("\nUse the solve_or_problem() function to solve any OR optimization problem!")
print("\nExample usage:")
print("""
result = solve_or_problem('''
A delivery company has 3 drivers and 5 customers to serve.
Each driver can serve multiple customers.
Travel times (in minutes) from drivers to customers:
Driver 1: [10, 15, 20, 25, 30]
Driver 2: [12, 18, 22, 28, 32]
Driver 3: [15, 20, 25, 30, 35]
Each driver has 120 minutes available.
Minimize total travel time while serving all customers.
''')
""")

# COMMAND ----------

# INTERACTIVE CELL: Paste your OR problem here and run this cell
# Uncomment and modify the question below to solve your own problem

your_question = """
A manufacturing company produces 3 types of products: X, Y, and Z.
Production requirements per unit:
- Product X: 2 hours machine time, 3 hours labor, profit $50
- Product Y: 3 hours machine time, 2 hours labor, profit $60
- Product Z: 1 hour machine time, 4 hours labor, profit $40

Available resources:
- Machine time: 100 hours per week
- Labor time: 120 hours per week

What is the optimal production plan to maximize profit?
"""

# Run the solver
result = solve_or_problem(your_question)

# Display results
print("\n" + "="*70)
print("SOLUTION SUMMARY")
print("="*70)
print(f"Success: {'✓ Yes' if result['success'] else '✗ No'}")
print(f"Optimal Solution: {result['solution']}")
print(f"Timestamp: {result['timestamp']}")
print("="*70)

# COMMAND ----------

# View the mathematical model
if result['math_model']:
    print("\n" + "="*70)
    print("MATHEMATICAL MODEL (AI-Generated)")
    print("="*70)
    print(result['math_model'])
    print("="*70)
else:
    print("\n⚠ No mathematical model was generated")

# COMMAND ----------

# View the Gurobi code (FULL CODE - NOT TRUNCATED)
if result['gurobi_code']:
    print("\n" + "="*70)
    print("GUROBI PYTHON CODE (AI-Generated)")
    print("="*70)
    print(result['gurobi_code'])
    print("="*70)
    print(f"\n📝 Total code length: {len(result['gurobi_code'])} characters")
else:
    print("\n⚠ No Gurobi code was generated")

# COMMAND ----------

# COMMAND ----------

# Summary
print("\n" + "="*60)
print("EXECUTION SUMMARY")
print("="*60)
print(f"Gurobi Optimization Test: {'✓ Success' if gurobi_success else '✗ Failed'}")
print(f"OR-LLM-Agent Demo: {'✓ Success' if success else '✗ Failed'}")
print(f"Interactive Solver: ✓ Ready for use")
print(f"\nAll results saved to: {OUTPUT_DIR}")
print("="*60)

print("\n" + "💡"*30)
print("QUICK START GUIDE")
print("💡"*30)
print("""
To solve your own OR problem, simply:

1. Modify the 'your_question' variable in the INTERACTIVE CELL
2. Run that cell to get the solution

The agent will:
  • Generate a mathematical model
  • Create Gurobi Python code
  • Execute and solve the optimization problem
  • Return the optimal solution

Rate limit friendly: Only 1 API request per problem!
""")

# COMMAND ----------

# List output files
print("\nGenerated Files:")
try:
    files = dbutils.fs.ls(OUTPUT_DIR)
    for file in files:
        print(f"  - {file.name} ({file.size} bytes)")
except Exception as e:
    print(f"Could not list files: {e}")