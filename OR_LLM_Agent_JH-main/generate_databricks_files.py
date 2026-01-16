#!/usr/bin/env python3
"""
Databricks Data Upload Script
This script helps upload your OR-LLM-Agent data to Databricks DBFS
"""

import os
import sys
import argparse
from pathlib import Path

def create_upload_script(local_data_dir, dbfs_data_dir="/dbfs/FileStore/or_llm_data"):
    """
    Create a Databricks notebook script for uploading data
    """

    upload_script = f'''# Databricks notebook source
# Data Upload Script for OR-LLM-Agent

# COMMAND ----------

# Create directories in DBFS
dbutils.fs.mkdirs("dbfs:/FileStore/or_llm_data")
dbutils.fs.mkdirs("dbfs:/FileStore/or_llm_data/datasets")
dbutils.fs.mkdirs("dbfs:/FileStore/or_llm_data/images")
dbutils.fs.mkdirs("dbfs:/FileStore/or_llm_results")

print("Created DBFS directories")

# COMMAND ----------

# Upload dataset files
dataset_files = [
    "BWOR.json",
    "IndustryOR.json",
    "MAMO_ComplexLP.json",
    "MAMO_EasyLP.json",
    "NL4OPT_with_optimal_solution.json",
    "question_lengths.txt"
]

for filename in dataset_files:
    local_path = f"file:/Workspace/Repos/jason-han_fedex/OR_LLM_Agent_JH/data/datasets/{{filename}}"
    dbfs_path = f"dbfs:/FileStore/or_llm_data/datasets/{{filename}}"

    try:
        dbutils.fs.cp(local_path, dbfs_path)
        print(f"Uploaded: {{filename}}")
    except Exception as e:
        print(f"Error uploading {{filename}}: {{e}}")

# COMMAND ----------

# Upload image files
image_files = [
    "bar_agent_mode.png",
    "bar_math_accuracy.png",
    "bar_math_error.png",
    "bar_model_ability.png",
    "bar_model_compare.png",
    "problems_distribution_pie.png",
    "problems_distribution_pie_no_text.png",
    "question_length_histogram.png",
    "types_distribution.png"
]

for filename in image_files:
    local_path = f"file:/Workspace/Repos/jason-han_fedex/OR_LLM_Agent_JH/data/images/{{filename}}"
    dbfs_path = f"dbfs:/FileStore/or_llm_data/images/{{filename}}"

    try:
        dbutils.fs.cp(local_path, dbfs_path)
        print(f"Uploaded: {{filename}}")
    except Exception as e:
        print(f"Error uploading {{filename}}: {{e}}")

# COMMAND ----------

# Verify uploads
print("=== DATASETS ===")
dataset_list = dbutils.fs.ls("dbfs:/FileStore/or_llm_data/datasets/")
for item in dataset_list:
    print(f"{{item.name}} - {{item.size}} bytes")

print("\\n=== IMAGES ===")
image_list = dbutils.fs.ls("dbfs:/FileStore/or_llm_data/images/")
for item in image_list:
    print(f"{{item.name}} - {{item.size}} bytes")

print("\\nData upload completed!")

# COMMAND ----------

# Test data loading
import json

try:
    # Test loading IndustryOR dataset
    with open("/dbfs/FileStore/or_llm_data/datasets/IndustryOR.json", 'r') as f:
        data = json.load(f)
    print(f"Successfully loaded IndustryOR dataset with {{len(data)}} entries")

    # Show sample entry
    if data:
        sample = data[0]
        print(f"Sample question: {{sample['question'][:100]}}...")
        print(f"Sample answer: {{sample['answer']}}")

except Exception as e:
    print(f"Error testing data loading: {{e}}")
'''

    return upload_script

def create_databricks_job_config():
    """
    Create a sample Databricks job configuration JSON
    """

    job_config = {
        "name": "OR-LLM-Agent-Evaluation",
        "timeout_seconds": 3600,
        "max_concurrent_runs": 1,
        "tasks": [
            {
                "task_key": "data_upload",
                "description": "Upload data files to DBFS",
                "notebook_task": {
                    "notebook_path": "/Workspace/Repos/jason-han_fedex/OR_LLM_Agent_JH/databricks_data_upload",
                    "base_parameters": {}
                },
                "existing_cluster_id": "your-cluster-id-here"
            },
            {
                "task_key": "evaluation",
                "description": "Run OR-LLM-Agent evaluation",
                "depends_on": [
                    {
                        "task_key": "data_upload"
                    }
                ],
                "notebook_task": {
                    "notebook_path": "/Workspace/Repos/jason-han_fedex/OR_LLM_Agent_JH/databricks_evaluation_notebook",
                    "base_parameters": {
                        "model_name": "o3-mini",
                        "max_cases": "10"
                    }
                },
                "existing_cluster_id": "your-cluster-id-here"
            }
        ]
    }

    return job_config

def main():
    parser = argparse.ArgumentParser(description="Generate Databricks migration files")
    parser.add_argument("--local-data-dir", default="./data",
                       help="Local data directory path")
    parser.add_argument("--output-dir", default="./databricks",
                       help="Output directory for generated files")

    args = parser.parse_args()

    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(exist_ok=True)

    # Generate upload script
    upload_script = create_upload_script(args.local_data_dir)
    upload_file = output_dir / "databricks_data_upload.py"

    with open(upload_file, 'w', encoding='utf-8') as f:
        f.write(upload_script)

    print(f"Generated data upload script: {upload_file}")

    # Generate job config
    job_config = create_databricks_job_config()
    job_file = output_dir / "databricks_job_config.json"

    import json
    with open(job_file, 'w', encoding='utf-8') as f:
        json.dump(job_config, f, indent=2)

    print(f"Generated job configuration: {job_file}")

    # Generate README for Databricks setup
    readme_content = f'''# Databricks Setup for OR-LLM-Agent

## Generated Files
- `databricks_data_upload.py`: Notebook for uploading data to DBFS
- `databricks_evaluation_notebook.py`: Main evaluation notebook
- `databricks_job_config.json`: Job configuration for automated runs
- `Databricks_Migration_Guide.md`: Comprehensive migration guide

## Quick Start

1. **Upload the generated notebooks to Databricks:**
   - Import `databricks_data_upload.py` as a notebook
   - Import `databricks_evaluation_notebook.py` as a notebook

2. **Run data upload first:**
   - Execute the data upload notebook to copy files to DBFS

3. **Configure your cluster:**
   - Install Gurobi: `pip install gurobipy==11.0.3`
   - Set up API keys as environment variables or Databricks secrets

4. **Run evaluation:**
   - Execute the evaluation notebook
   - Results will be saved to `dbfs:/FileStore/or_llm_results/`

## Important Notes

- **Gurobi License**: You need a Gurobi license. Academic licenses are free.
- **API Keys**: Store OpenAI/Anthropic keys in Databricks secrets for security.
- **Costs**: Monitor your Databricks usage costs, especially for compute time.
- **Data Paths**: Update file paths in the notebooks to match your Databricks setup.

## Troubleshooting

1. **Gurobi not found**: Ensure Gurobi is installed on your cluster
2. **Memory issues**: Increase cluster memory for large datasets
3. **API rate limits**: Add delays between API calls if hitting rate limits
4. **File not found**: Verify DBFS paths and file uploads

For detailed instructions, see `Databricks_Migration_Guide.md`.
'''

    readme_file = output_dir / "README_Databricks.md"
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(readme_content)

    print(f"Generated README: {readme_file}")
    print("\nDatabricks migration files generated successfully!")
    print("Next steps:")
    print("1. Upload the generated notebooks to your Databricks workspace")
    print("2. Set up your Databricks cluster with Gurobi")
    print("3. Configure API keys and secrets")
    print("4. Run the data upload notebook first")
    print("5. Run the evaluation notebook")

if __name__ == "__main__":
    main()