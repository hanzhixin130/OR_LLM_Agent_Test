# Databricks notebook source

# OR-LLM-Agent Evaluation on Databricks
# This notebook runs the OR-LLM-Agent evaluation using Gurobi on Databricks

# COMMAND ----------

# Install required packages
%pip install openai anthropic python-dotenv matplotlib numpy scipy gurobipy==11.0.3

# COMMAND ----------

# Set up environment variables (use Databricks secrets for security)
import os

# Option 1: Use Databricks secrets (recommended for production)
try:
    os.environ['OPENAI_API_KEY'] = dbutils.secrets.get(scope="your-secret-scope", key="openai-api-key")
    os.environ['ANTHROPIC_API_KEY'] = dbutils.secrets.get(scope="your-secret-scope", key="anthropic-api-key")
except:
    print("Warning: Databricks secrets not configured. Please set API keys manually or configure secrets.")

# Option 2: Manual setup (for testing - remove in production)
# os.environ['OPENAI_API_KEY'] = "your-openai-key-here"
# os.environ['ANTHROPIC_API_KEY'] = "your-anthropic-key-here"

# COMMAND ----------

# Verify installations
import sys
print(f"Python version: {sys.version}")

try:
    import gurobipy
    print(f"Gurobi version: {gurobipy.gurobi.version()}")
except Exception as e:
    print(f"Gurobi import error: {e}")

try:
    import openai
    print("OpenAI package available")
except Exception as e:
    print(f"OpenAI import error: {e}")

try:
    import anthropic
    print("Anthropic package available")
except Exception as e:
    print(f"Anthropic import error: {e}")

# COMMAND ----------

# Clone or copy your code to Databricks
# If using Databricks Repos, your code should already be available
# Otherwise, you can upload files or clone from Git

# For this example, assume code is in the workspace
import sys
sys.path.append('/Workspace/Repos/jason-han_fedex/OR_LLM_Agent_JH')

# COMMAND ----------

# Import your evaluation functions
from or_llm_eval_async_resilient import async_or_llm_agent
import asyncio
import json

# COMMAND ----------

# Function to run evaluation on Databricks
def run_evaluation_on_databricks(model_name="o3-mini",
                                dataset_path="/dbfs/FileStore/or_llm_data/datasets/IndustryOR.json",
                                use_math=True,
                                enable_debug=True,
                                max_cases=5):
    """
    Run OR-LLM-Agent evaluation on Databricks
    """

    # Load dataset
    try:
        with open(dataset_path, 'r', encoding='utf-8') as f:
            dataset = json.load(f)
        print(f"Loaded dataset with {len(dataset)} cases")
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return []

    results = []

    for i, item in enumerate(dataset[:max_cases]):
        question = item['question']
        expected_answer = item['answer']

        print(f"\n=== Processing case {i+1}/{max_cases} ===")
        print(f"Question: {question[:100]}...")

        try:
            # Run evaluation using asyncio
            success, result, math_model, executed_content, execution_output, attempt_history = asyncio.run(
                async_or_llm_agent(
                    question,
                    model_name=model_name,
                    use_math_model=use_math,
                    enable_debug=enable_debug
                )
            )

            results.append({
                'case_id': i+1,
                'question': question,
                'expected_answer': expected_answer,
                'result': result,
                'success': success,
                'math_model': math_model,
                'executed_content': executed_content,
                'model_name': model_name
            })

            print(f"Success: {success}")
            print(f"Result: {result}")

        except Exception as e:
            print(f"Error processing case {i+1}: {str(e)}")
            results.append({
                'case_id': i+1,
                'question': question,
                'expected_answer': expected_answer,
                'error': str(e),
                'model_name': model_name
            })

    return results

# COMMAND ----------

# Run evaluation
print("Starting OR-LLM-Agent evaluation on Databricks...")

results = run_evaluation_on_databricks(
    model_name="o3-mini",
    dataset_path="/dbfs/FileStore/or_llm_data/datasets/IndustryOR.json",
    max_cases=3  # Start with small number for testing
)

print(f"\nEvaluation completed. Processed {len(results)} cases.")

# COMMAND ----------

# Save results to Databricks DBFS
import pandas as pd
from datetime import datetime

# Convert to DataFrame for easier analysis
results_df = pd.DataFrame(results)

# Add timestamp
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_path = f"/dbfs/FileStore/or_llm_results/results_{timestamp}.json"

# Save as JSON
results_df.to_json(output_path, orient='records', indent=2, force_ascii=False)

print(f"Results saved to: {output_path}")

# COMMAND ----------

# Display results summary
successful_cases = sum(1 for r in results if r.get('success', False))
total_cases = len(results)

print("
=== EVALUATION SUMMARY ===")
print(f"Total cases processed: {total_cases}")
print(f"Successful cases: {successful_cases}")
print(f"Success rate: {successful_cases/total_cases*100:.1f}%" if total_cases > 0 else "N/A")

# COMMAND ----------

# Display detailed results
display(results_df)

# COMMAND ----------

# Optional: Create visualizations
try:
    import matplotlib.pyplot as plt

    # Success rate pie chart
    labels = ['Successful', 'Failed']
    sizes = [successful_cases, total_cases - successful_cases]
    colors = ['#4CAF50', '#F44336']

    plt.figure(figsize=(8, 6))
    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
    plt.title('OR-LLM-Agent Evaluation Results')
    plt.axis('equal')
    plt.show()

except Exception as e:
    print(f"Visualization error: {e}")

# COMMAND ----------

# Export to CSV for further analysis
csv_path = f"/dbfs/FileStore/or_llm_results/results_{timestamp}.csv"
results_df.to_csv(csv_path, index=False)
print(f"CSV export saved to: {csv_path}")

# COMMAND ----------

# Optional: Upload results to cloud storage (AWS S3, Azure Blob, etc.)
# Example for AWS S3:
"""
try:
    import boto3

    s3_client = boto3.client('s3')
    bucket_name = 'your-bucket-name'

    # Upload JSON results
    s3_client.upload_file(output_path, bucket_name, f'or_llm_results/results_{timestamp}.json')

    # Upload CSV results
    s3_client.upload_file(csv_path, bucket_name, f'or_llm_results/results_{timestamp}.csv')

    print(f"Results uploaded to S3 bucket: {bucket_name}")

except Exception as e:
    print(f"S3 upload error: {e}")
"""

print("Databricks evaluation notebook completed!")