import openai
import anthropic
import httpx
import os
import re
import subprocess
import sys
import tempfile

import json
import asyncio
import argparse
from itertools import zip_longest
from utils import (
    is_number_string,
    convert_to_number,
    extract_best_objective,
    eval_model_result
)

# Gurobi Compute Server connection parameters (can be overridden by environment variables)
GUROBI_PARAMS = {
    'CSManager': os.getenv('GUROBI_CS_MANAGER', '172.19.218.14:61080'),
    'CSAPIAccessID': os.getenv('GUROBI_CS_API_ACCESS_ID', '49f358d8-965a-4edb-bdfe-2f146bf00485'),
    'CSAPISecret': os.getenv('GUROBI_CS_API_SECRET', '41bec68c-92c1-4faf-9c01-7d9ab82fa21f'),
    'CSAppName': os.getenv('GUROBI_CS_APP_NAME', 'OR_LLM_Agent'),
    'CSTLSInsecure': int(os.getenv('GUROBI_CS_TLS_INSECURE', '0')),
    'CSQueueTimeout': int(os.getenv('GUROBI_CS_QUEUE_TIMEOUT', str(30*60))),
    'ServerTimeout': int(os.getenv('GUROBI_SERVER_TIMEOUT', '120')),
    'CSClientLog': int(os.getenv('GUROBI_CS_CLIENT_LOG', '3')),
    'CSPriority': int(os.getenv('GUROBI_CS_PRIORITY', '1')),
    'OutputFlag': int(os.getenv('GUROBI_OUTPUT_FLAG', '1')),
    'Threads': int(os.getenv('GUROBI_THREADS', '4')),
    'MIPGap': float(os.getenv('GUROBI_MIP_GAP', '0.01')),
    'TimeLimit': int(os.getenv('GUROBI_TIME_LIMIT', '3600')),
}

# Model presets for easy selection
MODEL_PRESETS = {
    'deepseek-free': 'openrouter/deepseek/deepseek-r1-0528:free',
    'claude-sonnet': 'claude-3-5-sonnet-20241022',
    'gpt-4': 'gpt-4',
}

# Prompt constants
MATH_MODEL_SYSTEM_PROMPT = (
    "You are an operations research expert. Based on the optimization problem provided by the user, construct a mathematical model that effectively models the original problem using mathematical (linear programming) expressions."
    "Focus on obtaining a correct mathematical model expression without too much concern for explanations."
    "This model will be used later to guide the generation of Gurobi code, and this step is mainly used to generate effective linear scale expressions."
)

CODE_GENERATION_SYSTEM_PROMPT = (
    "You are an operations research expert. Based on the operations research optimization problem provided by the user, construct a mathematical model and write complete, reliable Python code using Gurobi to solve the optimization problem."
    "The code should include necessary model construction, variable definition, constraint addition, objective function setting, solving, and result output."
    f"CRITICAL: Use Gurobi Compute Server. Start code with: GUROBI_PARAMS = {GUROBI_PARAMS}, then env = gp.Env(params=GUROBI_PARAMS), then model = gp.Model('model_name', env=env)."
    "\n\nIMPORTANT GUROBI API USAGE:"
    "\n- DON'T use gp.GRB.Status[model.Status] - Status is NOT subscriptable"
    "\n- DO check status: if model.Status == gp.GRB.OPTIMAL:"
    "\n- Status constants: gp.GRB.OPTIMAL (2), gp.GRB.INFEASIBLE (3), gp.GRB.UNBOUNDED (5)"
    "\n- Variable values: Use var.X (capital X), not var.x"
    "\n\nREQUIRED OUTPUT FORMAT (print to console):"
    "\n1. OPTIMIZATION SUMMARY - After solving, print:"
    "\n   - Optimal objective value: model.ObjVal"
    "\n   - Solution status: model.Status (with status name)"
    "\n   - Runtime: model.Runtime (seconds)"
    "\n   - MIP Gap: model.MIPGap (if applicable)"
    "\n   - Number of variables: model.NumVars"
    "\n   - Number of constraints: model.NumConstrs"
    "\n   - Number of nonzeros: model.NumNZs"
    "\n   - Presolve removed rows/columns: model.PresolveRemovedRows, model.PresolvedRemovedCols"
    "\n   - Simplex iterations: model.IterCount (if applicable)"
    "\n   - Node count: model.NodeCount (if MIP)"
    "\n   - Heuristics found: Check model attributes"
    "\n\n2. DECISION VARIABLES - For each variable with non-zero value:"
    "\n   - Variable name"
    "\n   - Variable definition/meaning (as comment in code)"
    "\n   - Optimal value: var.X"
    "\n   - Format: 'Variable_Name = Value  # Variable description'"
    "\n\nOutput in ```python\n{code}\n``` format without code explanation."
)

REQUEST_GUROBI_CODE_WITH_MATH_PROMPT = (
    "Based on the above mathematical model, write complete, reliable Python code using Gurobi to solve this operations research optimization problem."
    "The code should include necessary model construction, variable definition, constraint addition, objective function setting, solving, and result output."
    f"CRITICAL: Use Gurobi Compute Server. Start code with: GUROBI_PARAMS = {GUROBI_PARAMS}, then env = gp.Env(params=GUROBI_PARAMS), then model = gp.Model('model_name', env=env)."
    "\n\nREQUIRED OUTPUT FORMAT (print to console):"
    "\n1. OPTIMIZATION SUMMARY - After solving, print:"
    "\n   print('\\n=== OPTIMIZATION SUMMARY ===')"
    "\n   print(f'Optimal Objective: {model.ObjVal}')"
    "\n   print(f'Solution Status: {model.Status}')"
    "\n   print(f'Runtime: {model.Runtime:.2f} seconds')"
    "\n   print(f'MIP Gap: {model.MIPGap:.4f}' if model.IsMIP else 'N/A')"
    "\n   print(f'Variables: {model.NumVars}')"
    "\n   print(f'Constraints: {model.NumConstrs}')"
    "\n   print(f'Nonzeros: {model.NumNZs}')"
    "\n   print(f'Simplex Iterations: {model.IterCount}')"
    "\n   if model.IsMIP: print(f'Nodes Explored: {model.NodeCount}')"
    "\n\n2. DECISION VARIABLES - Print all variable values:"
    "\n   print('\\n=== DECISION VARIABLES ===')"
    "\n   for var in model.getVars():"
    "\n       if abs(var.X) > 1e-6:  # Only non-zero values"
    "\n           print(f'{var.VarName} = {var.X:.4f}  # [Add variable description]')"
    "\n\nOutput in ```python\n{code}\n``` format without code explanation."
)

ERROR_FIX_PROMPT_TEMPLATE = (
    "Code execution encountered an error, error message is as follows:\n{error_msg}\n\n"
    "COMMON GUROBI FIXES:\n"
    "- DON'T use gp.GRB.Status[model.Status] - Status is not subscriptable\n"
    "- DO use: if model.Status == gp.GRB.OPTIMAL: print('Optimal')\n"
    "- Status codes: OPTIMAL=2, INFEASIBLE=3, UNBOUNDED=5, etc.\n"
    "- To get status name: Use simple if-elif checks or dict mapping\n"
    "- Variable access: Use var.X (capital X) not var.x\n"
    "- Model info access: model.ObjVal, model.Runtime, model.NumVars, etc.\n\n"
    "Please fix the code and provide the complete executable code again."
)

INFEASIBLE_SOLUTION_PROMPT = (
    "The current model execution result is *infeasible*. Please carefully check the mathematical model and Gurobi code for errors that may cause infeasibility."
    "After checking, please re-output the Gurobi Python code."
    "Output in ```python\n{code}\n``` format without code explanation."
)

MAX_ATTEMPT_ERROR_PROMPT = (
    "The model code still has errors after multiple debugging attempts. Please carefully check if there are errors in the mathematical model."
    "After checking, please rebuild the Gurobi Python code."
    "Output in ```python\n{code}\n``` format without code explanation."
)

# Global client variables (will be initialized on first use)
openai_client = None
anthropic_client = None
openrouter_client = None

def initialize_clients():
    """
    Initialize API clients with current environment variables.
    This allows environment variables to be set programmatically before client creation.
    """
    global openai_client, anthropic_client, openrouter_client
    
    # Only load .env if keys aren't already set (allows Databricks to set them first)
    if not os.environ.get('OPENAI_API_KEY'):
        try:
            from dotenv import load_dotenv
            load_dotenv()
        except ImportError:
            pass  # dotenv not available in some environments
    
    # OpenAI API setup
    openai_api_data = dict(
        api_key = os.getenv("OPENAI_API_KEY") or os.environ.get("OPENAI_API_KEY"),
        base_url = os.getenv("OPENAI_API_BASE") or os.environ.get("OPENAI_API_BASE")
    )
    
    # Anthropic API setup
    anthropic_api_data = dict(
        api_key = os.getenv("CLAUDE_API_KEY") or os.environ.get("CLAUDE_API_KEY"),
    )
    
    # OpenRouter API setup
    openrouter_api_data = dict(
        api_key = os.getenv("OPENROUTER_API_KEY", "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"),
        base_url = "https://openrouter.ai/api/v1"
    )
    
    # Initialize clients
    openai_client = openai.AsyncOpenAI(
        api_key=openai_api_data['api_key'],
        base_url=openai_api_data['base_url'] if openai_api_data['base_url'] else None,
        http_client=httpx.AsyncClient(verify=False)
    )
    
    anthropic_client = anthropic.AsyncAnthropic(
        api_key=anthropic_api_data['api_key']
    )
    
    openrouter_client = openai.AsyncOpenAI(
        api_key=openrouter_api_data['api_key'],
        base_url=openrouter_api_data['base_url'],
        http_client=httpx.AsyncClient(verify=False)
    )
    
    return openai_client, anthropic_client, openrouter_client

# Try to initialize clients immediately (for backward compatibility)
try:
    initialize_clients()
except:
    # If initialization fails, clients will be initialized on first use
    pass

async def async_query_llm(messages, model_name="o3-mini", temperature=0.2, max_attempts=3, enable_reasoning=False):
    """
    Async version of query_llm that supports OpenAI, Claude, and OpenRouter models with retry functionality.
    Returns (success, result) tuple instead of raising exceptions after max attempts.
    
    Args:
        messages: List of conversation messages
        model_name: Model identifier string
        temperature: Sampling temperature
        max_attempts: Number of retry attempts for connection errors
        enable_reasoning: Enable reasoning mode for compatible models
    
    Returns:
        tuple: (success: bool, result: str or tuple)
    """
    import time
    
    # Ensure clients are initialized (important for Databricks environment)
    global openai_client, anthropic_client, openrouter_client
    if openai_client is None or anthropic_client is None or openrouter_client is None:
        initialize_clients()
    
    for attempt in range(max_attempts):
        try:
            # Check if model is Claude (Anthropic)
            if model_name.lower().startswith("claude"):
                # Convert OpenAI message format to Anthropic format
                system_message = next((m["content"] for m in messages if m["role"] == "system"), "")
                user_messages = [m["content"] for m in messages if m["role"] == "user"]
                assistant_messages = [m["content"] for m in messages if m["role"] == "assistant"]
                
                # Combine messages into a single conversation string
                conversation = system_message + "\n\n"
                for user_msg, asst_msg in zip_longest(user_messages, assistant_messages, fillvalue=None):
                    if user_msg:
                        conversation += f"Human: {user_msg}\n\n"
                    if asst_msg:
                        conversation += f"Assistant: {asst_msg}\n\n"
                
                # Add the final user message if there is one
                if len(user_messages) > len(assistant_messages):
                    conversation += f"Human: {user_messages[-1]}\n\n"

                response = await anthropic_client.messages.create(
                    model=model_name,
                    max_tokens=8192,
                    temperature=temperature,
                    messages=[{
                        "role": "user",
                        "content": conversation
                    }]
                )
                return True, response.content[0].text
            # Check if model is OpenRouter (includes models with deepseek/, google/, etc.)
            elif model_name.lower().startswith("openrouter/") or "/" in model_name:
                # Use OpenRouter client
                # Strip 'openrouter/' prefix if present for the actual API call
                actual_model = model_name.replace("openrouter/", "", 1) if model_name.startswith("openrouter/") else model_name
                extra_body = {}
                if enable_reasoning:
                    extra_body["reasoning"] = {"enabled": True}
                
                response = await openrouter_client.chat.completions.create(
                    model=actual_model,
                    messages=messages,
                    temperature=temperature,
                    extra_body=extra_body if extra_body else None
                )
                
                response_message = response.choices[0].message
                if enable_reasoning and hasattr(response_message, 'reasoning_details'):
                    return True, (response_message.content, response_message.reasoning_details)
                return True, response_message.content
            else:
                # Use OpenAI API
                response = await openai_client.chat.completions.create(
                    model=model_name,
                    messages=messages,
                    temperature=temperature
                )
                return True, response.choices[0].message.content
                
        except (openai.APIConnectionError, anthropic.APIConnectionError) as e:
            print(f"[Connection Error] Attempt {attempt + 1}/{max_attempts} failed for model {model_name}")
            print(f"[Connection Error] Error details: {str(e)}")
            print(f"[Connection Error] Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}")
            
            if attempt < max_attempts - 1:
                # Exponential backoff: 2^attempt seconds (2, 4, 8, ...)
                wait_time = 60 * (attempt + 1)
                print(f"[Connection Error] Retrying in {wait_time} seconds...")
                await asyncio.sleep(wait_time)
            else:
                print(f"[Connection Error] Max attempts ({max_attempts}) reached. Continuing with failure.")
                return False, f"Connection error after {max_attempts} attempts: {str(e)}"
                
        except Exception as e:
            # For other types of errors, don't retry
            print(f"[API Error] Non-connection error occurred with model {model_name}: {str(e)}")
            print(f"[API Error] Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}")
            return False, f"API error: {str(e)}"
    
    return False, "Unknown error occurred"

async def async_extract_and_execute_python_code(text_content):
    """
    Async version of extract_and_execute_python_code with 60-second timeout
    """
    python_code_blocks = re.findall(r'```python\s*([\s\S]*?)```', text_content)

    if not python_code_blocks:
        print("[Code Extraction] No Python code blocks found.")
        return False, "No Python code blocks found", ""

    for code_block in python_code_blocks:
        code_block = code_block.strip()
        if not code_block:
            print("[Code Extraction] Found empty Python code block, skipped.")
            continue

        print("\n" + "="*70)
        print("[Code Execution] GUROBI PYTHON CODE (Generated by AI)")
        print("="*70)
        print(code_block)
        print("="*70)
        print("[Code Execution] Starting execution...")
        try:
            with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as tmp_file:
                tmp_file.write(code_block)
                temp_file_path = tmp_file.name

            # Add timeout to prevent infinite loops or long-running code
            try:
                proc = await asyncio.create_subprocess_exec(
                    sys.executable,
                    temp_file_path,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                
                # Wait for process completion with 60-second timeout
                stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=60.0)
                
            except asyncio.TimeoutError:
                print("[Code Execution] Python code execution timeout (60 seconds) - possible infinite loop or long-running code")
                # Kill the process if it's still running
                try:
                    proc.kill()
                    await proc.wait()
                except:
                    pass
                return False, "Code execution timeout (60 seconds) - possible infinite loop", ""
            
            if proc.returncode == 0:
                print("[Code Execution] ✓ Python code executed successfully\n")
                print("[Output]")
                stdout_str = stdout.decode()
                print(stdout_str)
                
                best_obj = extract_best_objective(stdout_str)
                if best_obj is not None:
                    print(f"\n[Result] ✓ Best objective value: {best_obj}")
                else:
                    print("\n[Result] ⚠ No optimal solution value found")
                return True, str(best_obj), stdout_str
            else:
                print(f"[Code Execution] ✗ Python code execution failed\n")
                print("[Error Message]")
                stderr_str = stderr.decode()
                print(stderr_str)
                return False, stderr_str, ""

        except Exception as e:
            print(f"[Code Execution] ✗ Error occurred while executing Python code: {e}")
            return False, str(e), ""
        finally:
            if 'temp_file_path' in locals() and os.path.exists(temp_file_path):
                os.remove(temp_file_path)
        print("-" * 70)

    return False, "No valid code blocks executed", ""

async def async_generate_math_model(user_question, model_name="o3-mini"):
    """
    Generate mathematical model from user question
    """
    messages = [
        {"role": "system", "content": MATH_MODEL_SYSTEM_PROMPT},
        {"role": "user", "content": user_question}
    ]

    success, math_model = await async_query_llm(messages, model_name)
    if not success:
        print(f"[Math Model] ✗ Failed to generate mathematical model: {math_model}")
        return False, f"MATH_MODEL_FAILED: {math_model}"
    
    print("\n" + "="*70)
    print("[Math Model] MATHEMATICAL MODEL (Generated by AI)")
    print("="*70)
    print(math_model)
    print("="*70 + "\n")
    return True, math_model

async def async_generate_and_run_gurobi_code(user_question, model_name="o3-mini", math_model=None, enable_debug=False, max_attempts=5):
    """
    Generate Gurobi code either from user question directly or with math model
    """
    if math_model:
        # Build conversation with math model context
        messages = [
            {"role": "system", "content": MATH_MODEL_SYSTEM_PROMPT},
            {"role": "user", "content": user_question},
            {"role": "assistant", "content": math_model},
            {"role": "user", "content": REQUEST_GUROBI_CODE_WITH_MATH_PROMPT}
        ]
    else:
        # Direct code generation from user question
        messages = [
            {"role": "system", "content": CODE_GENERATION_SYSTEM_PROMPT},
            {"role": "user", "content": user_question}
        ]

    # Simple single-attempt version
    actual_attemps = 1
    if enable_debug:
        # Use the debug-enabled version with multiple attempts
        actual_attemps = max_attempts

    is_solve_success, result, executed_content, execution_output, attempt_history = await async_generate_or_code_solver(messages, model_name, actual_attemps)
    messages.append({"role": "assistant", "content": executed_content})
    return is_solve_success, result, messages, executed_content, execution_output, attempt_history

async def async_generate_or_code_solver(messages, model_name, max_attempts):
    """
    Async version that handles LLM failures gracefully with multiple attempts to fix code errors
    Returns: success, result, executed_content, execution_output, attempt_history
    """
    attempt_history = []
    
    success, gurobi_code = await async_query_llm(messages, model_name)
    if not success:
        print(f"[Code Generation] ✗ LLM failed to generate Gurobi code: {gurobi_code}")
        return False, f"CODE_GEN_ERROR: {gurobi_code}", "", "", attempt_history

    executed_content = f"{gurobi_code}"
    attempt = 0
    execution_output = ""
    
    while attempt < max_attempts:
        #error_msg is the error message when code execution failed, otherwise it is the best objective value
        success_exec, error_msg, execution_output = await async_extract_and_execute_python_code(executed_content)
        
        # Record this attempt
        attempt_info = {
            'attempt_number': attempt + 1,
            'success': success_exec,
            'result': error_msg if success_exec else 'FAILED',
            'error_message': error_msg if not success_exec else None,
            'code_snippet': executed_content[:500] + '...' if len(executed_content) > 500 else executed_content,
            'execution_output': execution_output[:500] + '...' if len(execution_output) > 500 else execution_output
        }
        attempt_history.append(attempt_info)
        
        if success_exec:
            return True, error_msg, executed_content, execution_output, attempt_history

        print(f"\n[Attempt {attempt + 1}] ✗ Attempt failed, requesting LLM to fix code...\n")

        messages.append({"role": "assistant", "content": gurobi_code})
        messages.append({"role": "user", "content": ERROR_FIX_PROMPT_TEMPLATE.format(error_msg=error_msg)})

        success, gurobi_code = await async_query_llm(messages, model_name)
        if not success:
            print(f"[Code Generation] ✗ LLM failed to generate Gurobi code: {gurobi_code}")
            return False, f"CODE_GEN_ERROR: {gurobi_code}", "", "", attempt_history
        
        executed_content = f"{gurobi_code}"

        print(f"\n[Attempt {attempt + 1}] Received fixed code, preparing to execute again...\n")
        attempt += 1

    print(f"[Max Attempts] Reached maximum number of attempts ({max_attempts}), could not execute code successfully.")
    return False, error_msg, executed_content, execution_output, attempt_history

async def async_or_llm_agent(user_question, model_name="o3-mini", use_math_model=False, enable_debug=False, max_attempts=5):
    """
    Main agent function that orchestrates math model generation and code generation
    """
    math_model = None
    attempt_history = []
    
    # Step 1: Generate math model if requested
    if use_math_model:
        success, math_model = await async_generate_math_model(user_question, model_name)
        if not success:
            return False, math_model, None, "", "", attempt_history
    
    # Step 2: Generate and execute Gurobi code
    is_solve_success, result, messages, executed_content, execution_output, attempt_history = await async_generate_and_run_gurobi_code(
        user_question, model_name, math_model, enable_debug, max_attempts
    )
    
    # Step 3: Handle unsuccessful results with additional debugging (only if debug enabled and math model was used)
    if use_math_model and enable_debug:
        if is_solve_success:
            if not is_number_string(result):
                print('\n[Debug] ⚠ Warning: No valid numerical solution found - attempting to fix infeasible solution')
                # Try to fix infeasible solution
                messages.append({"role": "user", "content": INFEASIBLE_SOLUTION_PROMPT})
                is_solve_success, result, executed_content, execution_output, debug_attempts = await async_generate_or_code_solver(messages, model_name, max_attempts=1)
                attempt_history.extend(debug_attempts)
        else:
            if not result.startswith("CODE_GEN_ERROR"):
                print('\n[Debug] ⚠ Warning: Maximum debug attempts reached - requesting model review')
                messages.append({"role": "user", "content": MAX_ATTEMPT_ERROR_PROMPT})
                is_solve_success, result, executed_content, execution_output, debug_attempts = await async_generate_or_code_solver(messages, model_name, max_attempts=2)
                attempt_history.extend(debug_attempts)
    
    return is_solve_success, result, math_model, executed_content, execution_output, attempt_history


async def process_single_case(i, d, args):
    """
    Process a single test case with failure tracking
    """
    user_question, answer = d['question'], d['answer']
    failure_reason = None
    
    try:
        is_solve_success, llm_result, math_model, executed_content, execution_output, attempt_history = await async_or_llm_agent(
            user_question, 
            args.model, 
            use_math_model=args.math,
            enable_debug=args.debug
        )
            
        if is_solve_success:
            print(f"\n[Final Result] ✓ Code executed successfully, optimal solution value: {llm_result}")
        else:
            print("\n[Final Result] ✗ Code execution failed.")
            if isinstance(llm_result, str) and llm_result.startswith("CODE_GEN_ERROR"):
                failure_reason = "CODE_GEN_ERROR"
            elif isinstance(llm_result, str) and llm_result.startswith("MATH_MODEL_FAILED"):
                failure_reason = "MATH_MODEL_FAILED"
            else:
                failure_reason = "CODE_EXECUTION_FAILED"
        
        print('=' * 70)
        
        pass_flag, correct_flag = eval_model_result(is_solve_success, llm_result, answer)
        
        print(f"\n{'='*70}")
        print(f"CASE #{i} SUMMARY")
        print(f"{'='*70}")
        print(f"Question: {user_question[:100]}...")
        print(f"\nGround Truth Answer: {answer}")
        print(f"LLM Result: {llm_result}")
        print(f"Solve Success: {is_solve_success}")
        print(f"\n[Evaluation] Run Pass: {pass_flag}, Solve Correct: {correct_flag}")
        print(f"{'='*70}\n")
        
        return llm_result, pass_flag, correct_flag, i, failure_reason
    
    except Exception as e:
        print(f"Task {i} failed with unexpected error: {str(e)}")
        failure_reason = f"UNEXPECTED_ERROR: {str(e)}"
        return None, False, False, i, failure_reason

def parse_args():
    """
    Parse command line arguments.
    
    Returns:
        argparse.Namespace: The parsed arguments
    """
    parser = argparse.ArgumentParser(
        description='Run optimization problem solving with LLMs (resilient async version)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Model Presets:
  o3-mini         : OpenAI O3-mini (default)
  deepseek-free   : {MODEL_PRESETS['deepseek-free']}
  pony-alpha      : {MODEL_PRESETS['pony-alpha']}
  claude-sonnet   : {MODEL_PRESETS['claude-sonnet']}
  gpt-4           : GPT-4

Examples:
  python or_llm_eval_async_resilient.py --model deepseek-free --math --debug
  python or_llm_eval_async_resilient.py --model pony-alpha --data_path data/datasets/BWOR.json
  python or_llm_eval_async_resilient.py --model openrouter/custom-model
        """
    )
    
    parser.add_argument('--math', action='store_true', 
                        help='Generate mathematical model first, then use it to guide code generation')
    parser.add_argument('--debug', action='store_true',
                        help='Enable debugging mode with multiple attempts to fix code errors')
    parser.add_argument('--model', type=str, default='o3-mini',
                        help='Model name or preset (deepseek-free, pony-alpha, o3-mini, claude-sonnet, gpt-4, or any custom model name)')
    parser.add_argument('--data_path', type=str, default='data/datasets/IndustryOR.json',
                        help='Path to the dataset JSON file (supports both JSONL and regular JSON formats)')
    
    args = parser.parse_args()
    
    # Resolve model preset to actual model name
    if args.model in MODEL_PRESETS:
        actual_model = MODEL_PRESETS[args.model]
        print(f"[Model Selection] Using preset '{args.model}' → {actual_model}")
        args.model = actual_model
    else:
        print(f"[Model Selection] Using custom model: {args.model}")
    
    return args

def load_dataset(data_path):
    """
    Load dataset from either JSONL format (IndustryOR.json, BWOR.json) or regular JSON format
    """
    dataset = {}
    
    with open(data_path, 'r', encoding='utf-8') as f:
        # Try to detect format by reading first line
        first_line = f.readline().strip()
        f.seek(0)  # Reset file pointer
        
        if first_line.startswith('{"en_question"') or first_line.startswith('{"cn_question"'):
            # JSONL format (IndustryOR.json, BWOR.json)
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if line:
                    try:
                        item = json.loads(line)
                        # Convert to expected format
                        dataset_item = {
                            'question': item.get('en_question', item.get('cn_question', '')),
                            'answer': item.get('en_answer', item.get('cn_answer', '')),
                            'difficulty': item.get('difficulty', 'Unknown'),
                            'id': item.get('id', line_num - 1)
                        }
                        # Use id as string key
                        dataset[str(dataset_item['id'])] = dataset_item
                    except json.JSONDecodeError as e:
                        print(f"Warning: Could not parse line {line_num}: {line}")
                        continue
        else:
            # Regular JSON format (legacy)
            dataset = json.load(f)
    
    return dataset

async def main():
    # Load dataset from JSON file
    args = parse_args()
    
    dataset = load_dataset(args.data_path)
    
    # Convert dataset items to a list for easier chunking
    dataset_items = list(dataset.items())
    
    # Process dataset in batches of 50
    batch_size = 50
    all_results = []
    total_batches = (len(dataset_items) + batch_size - 1) // batch_size  # Ceiling division
    
    for batch_num in range(total_batches):
        start_idx = batch_num * batch_size
        end_idx = min(start_idx + batch_size, len(dataset_items))
        batch_items = dataset_items[start_idx:end_idx]
        
        print(f"\n{'='*50}")
        print(f"Processing batch {batch_num + 1}/{total_batches} (cases {start_idx + 1}-{end_idx})")
        print(f"{'='*50}\n")
        
        # Create tasks for current batch
        tasks = []
        for i, d in batch_items:
            task = process_single_case(i, d, args)
            tasks.append(task)
        
        # Run current batch concurrently and gather results
        batch_results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle exceptions in batch results
        processed_batch_results = []
        for idx, result in enumerate(batch_results):
            if isinstance(result, Exception):
                task_id = batch_items[idx][0]  # Get the task ID
                print(f"Exception in task {task_id}: {str(result)}")
                processed_batch_results.append((None, False, False, task_id, f"EXCEPTION: {str(result)}"))
            else:
                processed_batch_results.append(result)
        
        all_results.extend(processed_batch_results)
        
        # Print batch summary
        batch_pass_count = sum(1 for _, pass_flag, _, _, _ in processed_batch_results if pass_flag)
        batch_correct_count = sum(1 for _, _, correct_flag, _, _ in processed_batch_results if correct_flag)
        print(f"\nBatch {batch_num + 1} Summary:")
        print(f"  Processed: {len(processed_batch_results)} cases")
        print(f"  Run pass: {batch_pass_count}")
        print(f"  Solve correct: {batch_correct_count}")
        print(f"  Completed: {end_idx}/{len(dataset_items)} total cases")
    
    # Process final results
    pass_count = sum(1 for _, pass_flag, _, _, _ in all_results if pass_flag)
    correct_count = sum(1 for _, _, correct_flag, _, _ in all_results if correct_flag)
    error_datas = [i for _, pass_flag, correct_flag, i, _ in all_results if not pass_flag or not correct_flag]
    
    # Track failure types
    failure_summary = {}
    failed_tasks = []
    for llm_result, pass_flag, correct_flag, task_id, failure_reason in all_results:
        if not pass_flag or not correct_flag:
            failed_tasks.append({
                'task_id': task_id,
                'pass_flag': pass_flag,
                'correct_flag': correct_flag,
                'failure_reason': failure_reason or 'UNKNOWN',
                'llm_result': llm_result
            })
            
            failure_type = failure_reason or 'UNKNOWN'
            if failure_type not in failure_summary:
                failure_summary[failure_type] = []
            failure_summary[failure_type].append(task_id)
    
    print(f"\n{'='*50}")
    print("FINAL RESULTS")
    print(f"{'='*50}")
    print(f'[Total {len(dataset)}] run pass: {pass_count}, solve correct: {correct_count}')
    print(f'[Total fails {len(error_datas)}] error datas: {error_datas}')
    
    print(f"\n{'='*50}")
    print("FAILURE ANALYSIS")
    print(f"{'='*50}")
    
    if failure_summary:
        print(f"Total failed tasks: {len(failed_tasks)}")
        print("\nFailure breakdown by type:")
        for failure_type, task_ids in failure_summary.items():
            print(f"  {failure_type}: {len(task_ids)} tasks")
            print(f"    Task IDs: {task_ids}")
        
        print(f"\nDetailed failure list:")
        for i, failure in enumerate(failed_tasks[:20]):  # Show first 20 failures
            print(f"  {i+1}. Task {failure['task_id']}: {failure['failure_reason']}")
            if failure['llm_result'] and len(str(failure['llm_result'])) < 100:
                print(f"     Result: {failure['llm_result']}")
        
        if len(failed_tasks) > 20:
            print(f"     ... and {len(failed_tasks) - 20} more failures")
    else:
        print("No failures detected!")

if __name__ == "__main__":
    # Running as script
    asyncio.run(main()) 