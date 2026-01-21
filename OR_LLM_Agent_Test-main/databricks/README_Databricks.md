# Databricks Setup for OR-LLM-Agent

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
