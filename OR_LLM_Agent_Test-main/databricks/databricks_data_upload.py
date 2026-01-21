# Databricks notebook source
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
    local_path = f"file:/Workspace/Repos/jason-han_fedex/OR_LLM_Agent_JH/data/datasets/{filename}"
    dbfs_path = f"dbfs:/FileStore/or_llm_data/datasets/{filename}"

    try:
        dbutils.fs.cp(local_path, dbfs_path)
        print(f"Uploaded: {filename}")
    except Exception as e:
        print(f"Error uploading {filename}: {e}")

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
    local_path = f"file:/Workspace/Repos/jason-han_fedex/OR_LLM_Agent_JH/data/images/{filename}"
    dbfs_path = f"dbfs:/FileStore/or_llm_data/images/{filename}"

    try:
        dbutils.fs.cp(local_path, dbfs_path)
        print(f"Uploaded: {filename}")
    except Exception as e:
        print(f"Error uploading {filename}: {e}")

# COMMAND ----------

# Verify uploads
print("=== DATASETS ===")
dataset_list = dbutils.fs.ls("dbfs:/FileStore/or_llm_data/datasets/")
for item in dataset_list:
    print(f"{item.name} - {item.size} bytes")

print("\n=== IMAGES ===")
image_list = dbutils.fs.ls("dbfs:/FileStore/or_llm_data/images/")
for item in image_list:
    print(f"{item.name} - {item.size} bytes")

print("\nData upload completed!")

# COMMAND ----------

# Test data loading
import json

try:
    # Test loading IndustryOR dataset
    with open("/dbfs/FileStore/or_llm_data/datasets/IndustryOR.json", 'r') as f:
        data = json.load(f)
    print(f"Successfully loaded IndustryOR dataset with {len(data)} entries")

    # Show sample entry
    if data:
        sample = data[0]
        print(f"Sample question: {sample['question'][:100]}...")
        print(f"Sample answer: {sample['answer']}")

except Exception as e:
    print(f"Error testing data loading: {e}")
