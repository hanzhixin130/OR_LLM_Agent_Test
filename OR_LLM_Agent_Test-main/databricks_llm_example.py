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

# IMPORTANT: Set up environment variables BEFORE importing or_llm_eval modules
def setup_environment():
    """
    Set up environment variables for API access and Gurobi
    Use Databricks secrets for production (recommended)
    MUST be called before importing or_llm_eval modules
    """
    # Check if API keys are already set (e.g., by user in first cell)
    if os.environ.get('OPENAI_API_KEY') and os.environ.get('OPENAI_API_BASE'):
        print("✓ API keys already set in environment")
        print(f"  - API Key length: {len(os.environ['OPENAI_API_KEY'])} characters")
        print(f"  - API Base: {os.environ['OPENAI_API_BASE']}")
    else:
        try:
            # Option 1: Use Databricks secrets (recommended for production)
            os.environ['OPENAI_API_KEY'] = dbutils.secrets.get(scope="your-secret-scope", key="openai-api-key")
            os.environ['OPENAI_API_BASE'] = dbutils.secrets.get(scope="your-secret-scope", key="openai-api-base")
            print("✓ API keys loaded from Databricks secrets")
        except:
            # Option 2: Load from .env file (for local testing)
            from dotenv import load_dotenv
            load_dotenv()
            
            openai_key = os.getenv('OPENAI_API_KEY')
            openai_base = os.getenv('OPENAI_API_BASE')
            
            if openai_key and openai_base:
                os.environ['OPENAI_API_KEY'] = openai_key
                os.environ['OPENAI_API_BASE'] = openai_base
                print("✓ API keys loaded from .env file")
                print(f"  - API Key length: {len(openai_key)} characters")
                print(f"  - API Base: {openai_base}")
                print(f"  - Key prefix: {openai_key[:15]}...")
            else:
                print("✗ Error: Could not load API keys from secrets or .env file")
                print("  Please configure Databricks secrets or create a .env file with OPENAI_API_KEY and OPENAI_API_BASE")
                raise ValueError("API keys not found")
    
    # Set up Gurobi connection parameters if not already set
    if not os.environ.get('GUROBI_CS_MANAGER'):
        print("\\n✓ Setting Gurobi Compute Server parameters")
        os.environ['GUROBI_CS_MANAGER'] = '172.19.218.14:61080'
        os.environ['GUROBI_CS_API_ACCESS_ID'] = '49f358d8-965a-4edb-bdfe-2f146bf00485'
        os.environ['GUROBI_CS_API_SECRET'] = '41bec68c-92c1-4faf-9c01-7d9ab82fa21f'
        os.environ['GUROBI_CS_APP_NAME'] = 'OR_LLM_Agent_Databricks'
        print(f"  - CSManager: {os.environ['GUROBI_CS_MANAGER']}")
    else:
        print("\\n✓ Gurobi parameters already set in environment")

# Set up environment first
setup_environment()

# COMMAND ----------

# NOW import or_llm_eval modules (after environment is set up)

# Gurobi Compute Server connection parameters (for direct use in this notebook)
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

# Enhanced logging class for tracking agent processes
class AgentLogger:
    """
    Logger for tracking Mathematical Agent, Coding Agent, and Debugging Agent processes
    """
    def __init__(self, output_dir):
        self.output_dir = output_dir
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_folder = os.path.join(output_dir, f"run_{self.timestamp}")
        self.logs = []
        
        # Create timestamped folder
        os.makedirs(self.log_folder, exist_ok=True)
        print(f"✓ Created timestamped output folder: {self.log_folder}")
        
    def log_agent_step(self, agent_name, step_type, content, metadata=None):
        """
        Log a step from any agent
        
        Args:
            agent_name: "Mathematical Agent", "Coding Agent", or "Debugging Agent"
            step_type: "thinking", "action", "result", "error"
            content: The actual content to log
            metadata: Optional dict with additional info (attempt_number, model_name, etc.)
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        log_entry = {
            'timestamp': timestamp,
            'agent': agent_name,
            'step_type': step_type,
            'content': content,
            'metadata': metadata or {}
        }
        self.logs.append(log_entry)
        
        # Print to console
        print(f"\n[{timestamp}] {agent_name} - {step_type.upper()}")
        if metadata:
            print(f"  Metadata: {json.dumps(metadata, indent=2)}")
        print(f"  {content[:200]}..." if len(str(content)) > 200 else f"  {content}")
        
    def save_logs(self):
        """Save all logs to file"""
        log_file = os.path.join(self.log_folder, "agent_process_log.txt")
        
        with open(log_file, "w", encoding='utf-8') as f:
            f.write("="*80 + "\n")
            f.write("OR-LLM-AGENT DETAILED PROCESS LOG\n")
            f.write("="*80 + "\n")
            f.write(f"Run Timestamp: {self.timestamp}\n")
            f.write(f"Total Log Entries: {len(self.logs)}\n")
            f.write("="*80 + "\n\n")
            
            for entry in self.logs:
                f.write(f"\n{'='*80}\n")
                f.write(f"[{entry['timestamp']}] {entry['agent']} - {entry['step_type'].upper()}\n")
                if entry['metadata']:
                    f.write(f"Metadata: {json.dumps(entry['metadata'], indent=2)}\n")
                f.write(f"{'-'*80}\n")
                f.write(f"{entry['content']}\n")
                
        print(f"\n✓ Agent process log saved to: {log_file}")
        return log_file
        
    def save_json_logs(self):
        """Save logs in JSON format for programmatic analysis"""
        json_file = os.path.join(self.log_folder, "agent_process_log.json")
        
        with open(json_file, "w", encoding='utf-8') as f:
            json.dump({
                'run_timestamp': self.timestamp,
                'total_entries': len(self.logs),
                'logs': self.logs
            }, f, indent=2, ensure_ascii=False)
            
        print(f"✓ JSON log saved to: {json_file}")
        return json_file

# COMMAND ----------

def extract_and_save_variables(gurobi_code, execution_output, log_folder):
    """
    Extract decision variables from Gurobi code and execution output
    
    Args:
        gurobi_code: The generated Gurobi Python code
        execution_output: Console output from code execution
        log_folder: Folder to save the variables file
    """
    import re
    
    variables = []
    variable_values = {}
    
    # Parse execution output for variable values
    if execution_output and "=== DECISION VARIABLES ===" in execution_output:
        lines = execution_output.split('\n')
        in_var_section = False
        for line in lines:
            if "=== DECISION VARIABLES ===" in line:
                in_var_section = True
                continue
            if in_var_section and "===" in line:
                break
            if in_var_section and '=' in line:
                # Parse format: "Variable_Name = Value  # Description"
                try:
                    if '#' in line:
                        parts = line.split('#')
                        var_part = parts[0].strip()
                        description = parts[1].strip()
                    else:
                        var_part = line.strip()
                        description = "No description"
                    
                    if '=' in var_part:
                        var_name, var_value = var_part.split('=', 1)
                        variable_values[var_name.strip()] = {
                            'value': float(var_value.strip()),
                            'description': description
                        }
                except Exception as e:
                    pass
    
    # Extract variable declarations (addVar, addVars patterns)
    var_patterns = [
        r'(\w+)\s*=\s*model\.addVar\([^)]*name\s*=\s*["\']([^"\']+)["\'][^)]*\)',
        r'(\w+)\s*=\s*model\.addVars\([^)]*\)',
        r'(\w+)\s*=\s*model\.addVar\(',
    ]
    
    for pattern in var_patterns:
        matches = re.finditer(pattern, gurobi_code)
        for match in matches:
            var_name = match.group(1) if match.lastindex >= 1 else "unknown"
            if var_name not in variables:
                variables.append(var_name)
    
    # Save variables file with comprehensive information
    var_file = os.path.join(log_folder, "decision_variables.txt")
    with open(var_file, "w", encoding='utf-8') as f:
        f.write("="*80 + "\n")
        f.write("DECISION VARIABLES REPORT\n")
        f.write("="*80 + "\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total variables defined: {len(variables)}\n")
        f.write(f"Non-zero variables: {len(variable_values)}\n")
        f.write("="*80 + "\n\n")
        
        if variable_values:
            f.write("VARIABLE VALUES (Non-zero only):\n")
            f.write("-"*80 + "\n")
            f.write(f"{'Variable Name':<35} {'Value':<15} {'Description'}\n")
            f.write("-"*80 + "\n")
            for var_name, var_info in sorted(variable_values.items()):
                f.write(f"{var_name:<35} {var_info['value']:<15.4f} {var_info['description']}\n")
            f.write("-"*80 + "\n\n")
        
        f.write("\nALL VARIABLES DEFINED IN CODE:\n")
        f.write("-"*80 + "\n")
        for idx, var in enumerate(variables, 1):
            value_str = ""
            if var in variable_values:
                value_str = f" = {variable_values[var]['value']:.4f}"
            f.write(f"{idx:3d}. {var}{value_str}\n")
            
    print(f"✓ Decision variables saved to: {var_file}")
    return var_file

# COMMAND ----------

def create_sensitivity_analysis_template(gurobi_code, log_folder, question):
    """
    Create a Python file template for sensitivity analysis
    
    Args:
        gurobi_code: The generated Gurobi Python code
        log_folder: Folder to save the sensitivity analysis file
        question: The original OR problem question
    """
    sensitivity_file = os.path.join(log_folder, "sensitivity_analysis.py")
    
    template = f'''"""
Sensitivity Analysis Template
Generated from OR-LLM-Agent

Original Problem:
{question}

Instructions:
1. Modify constraint coefficients in the marked sections
2. Change objective function coefficients
3. Adjust resource limits
4. Run this file to see how the solution changes
"""

import gurobipy as gp
from gurobipy import GRB

# Gurobi Compute Server connection parameters
GUROBI_PARAMS = {{
    "CSManager": "172.19.218.14:61080",
    "CSAPIAccessID": "49f358d8-965a-4edb-bdfe-2f146bf00485",
    "CSAPISecret": "41bec68c-92c1-4faf-9c01-7d9ab82fa21f",
    'CSAppName': 'cf_branch_NRI_fleet_assignment_model_run',
    'CSTLSInsecure': 0,
    'CSQueueTimeout': 30*60,
    'ServerTimeout': 120,
    'CSClientLog': 3,
    'CSPriority': 1,
    'OutputFlag': 1,
    'Threads': 4,
    'MIPGap': 0.01,
    'TimeLimit': 3600,
}}

def run_sensitivity_analysis():
    """
    Run sensitivity analysis by modifying parameters
    
    Modify the sections marked with ### SENSITIVITY PARAMETER ###
    to test how changes affect the solution
    """
    print("="*70)
    print("SENSITIVITY ANALYSIS")
    print("="*70)
    
    # Original Gurobi Code (with marked sensitivity parameters)
{gurobi_code}
    
    print("\\n" + "="*70)
    print("Sensitivity analysis complete")
    print("Modify the marked parameters above and rerun to test different scenarios")
    print("="*70)

if __name__ == "__main__":
    run_sensitivity_analysis()
'''
    
    with open(sensitivity_file, "w", encoding='utf-8') as f:
        f.write(template)
    
    print(f"✓ Sensitivity analysis template saved to: {sensitivity_file}")
    return sensitivity_file

# COMMAND ----------

def save_optimization_summary(success, result, math_model, execution_output, attempt_history, log_folder):
    """
    Save optimization summary with all key metrics from Gurobi and attempt history
    
    Args:
        success: Whether optimization was successful
        result: The optimal solution value
        math_model: The mathematical model generated
        execution_output: Console output from Gurobi execution
        attempt_history: List of all attempts made
        log_folder: Folder to save the summary
    """
    summary_file = os.path.join(log_folder, "optimization_summary.txt")
    
    # Parse Gurobi statistics from execution output
    gurobi_stats = {}
    if execution_output and "=== OPTIMIZATION SUMMARY ===" in execution_output:
        lines = execution_output.split('\n')
        in_summary_section = False
        for line in lines:
            if "=== OPTIMIZATION SUMMARY ===" in line:
                in_summary_section = True
                continue
            if in_summary_section and "===" in line:
                break
            if in_summary_section and ':' in line:
                try:
                    key, value = line.split(':', 1)
                    gurobi_stats[key.strip()] = value.strip()
                except:
                    pass
    
    with open(summary_file, "w", encoding='utf-8') as f:
        f.write("="*80 + "\n")
        f.write("OPTIMIZATION SUMMARY REPORT\n")
        f.write("="*80 + "\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Status: {'✓ SUCCESS' if success else '✗ FAILED'}\n")
        f.write(f"Total Attempts: {len(attempt_history)}\n")
        f.write("="*80 + "\n\n")
        
        # ATTEMPT SUMMARY
        if attempt_history:
            f.write("ATTEMPT SUMMARY:\n")
            f.write("-"*80 + "\n")
            for attempt in attempt_history:
                status_icon = '✓' if attempt['success'] else '✗'
                f.write(f"  Attempt {attempt['attempt_number']}: {status_icon} {attempt['result']}\n")
            f.write("-"*80 + "\n\n")
        
        # GUROBI SOLVER STATISTICS
        f.write("GUROBI SOLVER STATISTICS:\n")
        f.write("-"*80 + "\n")
        if gurobi_stats:
            for key, value in gurobi_stats.items():
                f.write(f"  {key:<30}: {value}\n")
        else:
            f.write(f"  Optimal Objective Value: {result}\n")
            f.write(f"  (Note: Enable detailed output in generated code for full statistics)\n")
        f.write("-"*80 + "\n\n")
        
        # MATHEMATICAL MODEL
        if math_model:
            f.write("MATHEMATICAL MODEL:\n")
            f.write("-"*80 + "\n")
            f.write(str(math_model))
            f.write("\n" + "-"*80 + "\n\n")
        
        # FILE REFERENCES
        f.write("GENERATED FILES:\n")
        f.write("-"*80 + "\n")
        f.write("  1. agent_process_log.txt       - Detailed agent thinking/action log\n")
        f.write("  2. agent_process_log.json      - Machine-readable log\n")
        f.write("  3. decision_variables.txt      - Variable definitions and values\n")
        f.write("  4. sensitivity_analysis.py     - Template for sensitivity analysis\n")
        f.write("  5. optimization_summary.txt    - This file\n")
        f.write("  6. gurobi_code.py              - Full executable Gurobi code\n")
        f.write("  7. main_results.txt            - Complete results with all attempts\n")
        f.write("-"*80 + "\n\n")
        
        # INTERPRETATION GUIDE
        f.write("KEY METRICS EXPLANATION:\n")
        f.write("-"*80 + "\n")
        f.write("  • Optimal Objective: Final value of the objective function\n")
        f.write("  • Solution Status: Model status (2=Optimal, 3=Infeasible, etc.)\n")
        f.write("  • Runtime: Total time spent solving (seconds)\n")
        f.write("  • MIP Gap: Optimality gap for MIP problems (smaller = better)\n")
        f.write("  • Variables: Total number of decision variables\n")
        f.write("  • Constraints: Total number of constraints\n")
        f.write("  • Nonzeros: Non-zero coefficients in constraint matrix\n")
        f.write("  • Simplex Iterations: Iterations for LP\n")
        f.write("  • Nodes Explored: Branch-and-bound nodes for MIP\n")
        f.write("-"*80 + "\n")
        
    print(f"✓ Optimization summary saved to: {summary_file}")
    return summary_file

# COMMAND ----------

def run_or_llm_agent(user_question=None):
    """
    Run the OR-LLM-Agent evaluation using async_or_llm_agent function
    This runs directly in the Databricks environment with enhanced logging
    
    Args:
        user_question: Optional custom question. If None, uses default test question.
    """
    print("\n" + "="*60)
    print("OR-LLM-AGENT EVALUATION WITH ENHANCED LOGGING")
    print("="*60)

    try:
        # Initialize logger
        logger = AgentLogger(OUTPUT_DIR_LOCAL)
        logger.log_agent_step("System", "initialization", 
                            "Starting OR-LLM-Agent evaluation with enhanced logging",
                            {'model': 'deepseek/deepseek-r1', 'use_math_model': True, 'enable_debug': True})
        
        # Add project path to sys.path if using Databricks Repos
        project_path = '/Workspace/Repos/jason-han_fedex/OR_LLM_Agent_JH/OR_LLM_Agent_Test-main'
        if os.path.exists(project_path) and project_path not in sys.path:
            sys.path.insert(0, project_path)
            logger.log_agent_step("System", "action", f"Added project path: {project_path}")
        elif os.getcwd() not in sys.path:
            sys.path.insert(0, os.getcwd())
            logger.log_agent_step("System", "action", f"Added current directory to path: {os.getcwd()}")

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

        logger.log_agent_step("System", "action", 
                            "Received optimization problem",
                            {'question_length': len(test_question)})
        print(f"\nQuestion: {test_question.strip()[:200]}...")
        print(f"\nModel: deepseek/deepseek-r1-0528:free")
        print("Running evaluation...")

        # Log Mathematical Agent start
        logger.log_agent_step("Mathematical Agent", "thinking", 
                            "Starting mathematical model generation from problem description",
                            {'model': 'deepseek/deepseek-r1-0528:free', 'step': 'math_model_generation'})

        # Verify API keys are set before calling agent
        api_key = os.environ.get('OPENAI_API_KEY')
        api_base = os.environ.get('OPENAI_API_BASE')
        
        if not api_key or not api_base:
            error_msg = "API keys not found in environment. Please run setup_environment() first."
            logger.log_agent_step("System", "error", error_msg)
            raise ValueError(error_msg)
        
        print(f"  ✓ Using API Base: {api_base}")
        print(f"  ✓ API Key configured ({len(api_key)} characters)")

        # Run the agent with error handling
        try:
            success, result, math_model, executed_content, execution_output, attempt_history = asyncio.run(
                async_or_llm_agent(
                    test_question,
                    model_name="deepseek/deepseek-r1-0528:free",
                    use_math_model=True,
                    enable_debug=True
                )
            )
        except Exception as api_error:
            error_msg = f"API_ERROR: {str(api_error)}"
            logger.log_agent_step("System", "error", 
                                f"API call failed: {error_msg}",
                                {'error_type': type(api_error).__name__})
            print(f"\n✗ API Error: {api_error}")
            
            # Check if it's an authentication error
            if "401" in str(api_error) or "User not found" in str(api_error):
                print("\n⚠ Authentication Error:")
                print("  Your OpenRouter API key may be invalid or expired.")
                print("  Please check:")
                print(f"    1. API Key in .env file (currently: {api_key[:15]}...)")
                print("    2. Visit https://openrouter.ai/keys to verify your key")
                print("    3. Make sure you have sufficient credits")
            
            raise
        
        # Log Mathematical Agent result
        if math_model:
            logger.log_agent_step("Mathematical Agent", "result", 
                                f"Mathematical model generated successfully",
                                {'model_length': len(str(math_model))})
            logger.log_agent_step("Mathematical Agent", "action", 
                                str(math_model))
        
        # Log Coding Agent activity
        if executed_content:
            logger.log_agent_step("Coding Agent", "thinking",
                                "Converting mathematical model to Gurobi Python code",
                                {'model': 'deepseek/deepseek-r1-0528:free', 'step': 'code_generation'})
            logger.log_agent_step("Coding Agent", "result",
                                f"Gurobi code generated successfully",
                                {'code_length': len(executed_content)})
            logger.log_agent_step("Coding Agent", "action",
                                executed_content)
        
        # Log Debugging Agent activity (if debug was enabled)
        if success:
            logger.log_agent_step("Debugging Agent", "result",
                                f"Code executed successfully - Optimal solution found",
                                {'optimal_value': str(result)})
        else:
            logger.log_agent_step("Debugging Agent", "error",
                                f"Optimization failed or could not find solution",
                                {'result': str(result)})

        # Print detailed results to console
        print("\n" + "="*70)
        print("OR-LLM-AGENT EVALUATION RESULTS")
        print("="*70)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Model: deepseek/deepseek-r1")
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

        # Save all logs and outputs to timestamped folder
        logger.log_agent_step("System", "action", "Saving all outputs to timestamped folder")
        
        # 1. Save agent process logs
        logger.save_logs()
        logger.save_json_logs()
        
        # 2. Save optimization summary
        save_optimization_summary(success, result, math_model, execution_output, attempt_history, logger.log_folder)
        
        # 3. Extract and save decision variables
        if executed_content:
            extract_and_save_variables(executed_content, execution_output, logger.log_folder)
            
            # 4. Save full Gurobi code as executable Python file
            gurobi_code_file = os.path.join(logger.log_folder, "gurobi_code.py")
            with open(gurobi_code_file, "w", encoding='utf-8') as f:
                f.write("# Generated Gurobi Python Code\n")
                f.write("# From OR-LLM-Agent\n\n")
                f.write(executed_content)
            print(f"✓ Gurobi code saved to: {gurobi_code_file}")
            
            # 5. Create sensitivity analysis template
            create_sensitivity_analysis_template(executed_content, logger.log_folder, test_question)
        
        # 6. Save main results file with all attempts
        main_results_file = os.path.join(logger.log_folder, "main_results.txt")
        with open(main_results_file, "w", encoding='utf-8') as f:
            f.write("="*80 + "\n")
            f.write("OR-LLM-AGENT EVALUATION RESULTS\n")
            f.write("="*80 + "\n")
            f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Model: deepseek/deepseek-r1-0528:free\n")
            f.write(f"Final Status: {'✓ SUCCESS' if success else '✗ FAILED'}\n")
            f.write(f"Final Optimal Solution: {result}\n")
            f.write(f"Total Attempts: {len(attempt_history)}\n")
            f.write("="*80 + "\n\n")
            
            f.write("QUESTION:\n")
            f.write("-"*80 + "\n")
            f.write(f"{test_question}\n")
            f.write("-"*80 + "\n\n")
            
            # Write all attempts information
            if attempt_history:
                f.write("="*80 + "\n")
                f.write("ALL ATTEMPTS DETAILS\n")
                f.write("="*80 + "\n\n")
                
                for attempt in attempt_history:
                    f.write(f"{'='*80}\n")
                    f.write(f"ATTEMPT #{attempt['attempt_number']}\n")
                    f.write(f"{'='*80}\n")
                    f.write(f"Status: {'✓ SUCCESS' if attempt['success'] else '✗ FAILED'}\n")
                    f.write(f"Result: {attempt['result']}\n")
                    
                    if attempt.get('error_message'):
                        f.write(f"\nError Message:\n")
                        f.write(f"{'-'*80}\n")
                        f.write(f"{attempt['error_message']}\n")
                        f.write(f"{'-'*80}\n")
                    
                    if attempt.get('execution_output'):
                        f.write(f"\nExecution Output:\n")
                        f.write(f"{'-'*80}\n")
                        f.write(f"{attempt['execution_output']}\n")
                        f.write(f"{'-'*80}\n")
                    
                    f.write(f"\nCode Snippet (first 500 chars):\n")
                    f.write(f"{'-'*80}\n")
                    f.write(f"{attempt['code_snippet']}\n")
                    f.write(f"{'-'*80}\n\n")
            
            # Mathematical model
            if math_model:
                f.write("="*80 + "\n")
                f.write("MATHEMATICAL MODEL:\n")
                f.write("="*80 + "\n")
                f.write(str(math_model) + "\n\n")
            
            # Final successful code
            if executed_content:
                f.write("="*80 + "\n")
                f.write("FINAL GUROBI PYTHON CODE:\n")
                f.write("="*80 + "\n")
                f.write(str(executed_content) + "\n\n")
        
        print(f"\n✓ Main results saved to: {main_results_file}")
        
        # Print summary of all generated files
        print("\n" + "="*70)
        print("GENERATED FILES SUMMARY")
        print("="*70)
        print(f"Output Folder: {logger.log_folder}")
        print(f"\n📁 Files created:")
        print(f"  1. agent_process_log.txt - Detailed thinking/action log (text)")
        print(f"  2. agent_process_log.json - Machine-readable log (JSON)")
        print(f"  3. optimization_summary.txt - Summary of optimization results")
        print(f"  4. decision_variables.txt - Extracted decision variables")
        print(f"  5. gurobi_code.py - Executable Gurobi Python code")
        print(f"  6. sensitivity_analysis.py - Template for sensitivity analysis")
        print(f"  7. main_results.txt - Complete results file")
        print("="*70)

        return success, result, math_model, executed_content, logger.log_folder

    except ImportError as e:
        error_msg = f"✗ Import error: {e}\nMake sure or_llm_eval_async_resilient.py is available in the workspace."
        print(error_msg)
        try:
            with open(OUTPUT_DIR_LOCAL + "or_llm_agent_error.txt", "w") as f:
                f.write(error_msg)
        except:
            pass
        return False, error_msg, None, "", None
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
        return False, error_msg, None, "", None

# COMMAND ----------

# Interactive Chat Interface for OR Problems
def solve_or_problem(question):
    """
    Solve a single OR optimization problem using the OR-LLM-Agent
    
    Args:
        question (str): The operations research problem to solve
        
    Returns:
        dict: Results containing success status, solution, math model, code, and log folder
        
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
    
    success, result, math_model, executed_content, log_folder = run_or_llm_agent(question)
    
    return {
        'success': success,
        'solution': result,
        'math_model': math_model,
        'gurobi_code': executed_content,
        'log_folder': log_folder,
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

success, result, math_model, executed_content, log_folder = run_or_llm_agent()

if success:
    print("\n✓ OR-LLM-Agent evaluation completed successfully")
    print(f"\n📊 Solution: {result}")
    print(f"\n📁 All outputs saved to: {log_folder}")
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
print(f"Log Folder: {result['log_folder']}")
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

# View all generated files in the log folder
if result['log_folder']:
    print("\n" + "="*70)
    print("GENERATED FILES IN LOG FOLDER")
    print("="*70)
    print(f"Folder: {result['log_folder']}\n")
    
    try:
        files = os.listdir(result['log_folder'])
        for idx, file in enumerate(files, 1):
            file_path = os.path.join(result['log_folder'], file)
            file_size = os.path.getsize(file_path)
            print(f"  {idx}. {file} ({file_size:,} bytes)")
    except Exception as e:
        print(f"Could not list files: {e}")
    print("="*70)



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
    
# COMMAND ----------

your_question = """
A company has decided to use 1000 thousand dollars of a new product development fund to invest in the development of three new products: A, B, and C. Forecasted return on investment (ROI) for each product is: Product A: 5%, Product B: 7%, Product C: 10%. Due to associated risks, the company has defined the following priority constraints: 
1. At least 300 thousand dollars must be invested in Product A. 
2. To diversify investment risk, no single product may receive more than 35% of the total fund. 
3. At least 100 thousand dollars (i.e., 10% of 1 million dollars) must be reserved for emergency use.
4. The objective is to maximize total profit from the investment.
Please formulate a model to maximize the total investment profit (in thousand dollars).
"""
# Run the solver
result = solve_or_problem(your_question)
# Display results
print("\n" + "="*60)
print("SOLUTION RESULTS")
print("="*60)
print(f"Success: {result['success']}")
print(f"Optimal Solution: {result['solution']}")
print(f"\nTimestamp: {result['timestamp']}")