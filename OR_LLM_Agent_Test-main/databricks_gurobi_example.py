import gurobipy as gp
from gurobipy import GRB

# Gurobi Compute Server connection parameters
GUROBI_CONNECTION_PARAMS = {
    # For Compute Server you need at least this
    "CSManager": "172.19.218.14:61080",
    "CSAPIAccessID": "49f358d8-965a-4edb-bdfe-2f146bf00485",
    "CSAPISecret": "41bec68c-92c1-4faf-9c01-7d9ab82fa21f",
    'CSAppName': 'cf_branch_NRI_fleet_assignment_model_run',
    'CSTLSInsecure': 0,
    'CSQueueTimeout': 30*60,
    'ServerTimeout': 120,
    'CSClientLog': 3,
    'CSPriority': 1
}

# Output directory path
OUTPUT_DIR = "/FileStore/JH_folder/GenAI/OR_LLM_AGENT_TEST/"

def run_gurobi_optimization():
    """
    Example function to run a simple optimization problem using Gurobi Compute Server.
    This demonstrates connecting to the remote Gurobi server with the provided parameters.
    Results are saved to the specified output directory.
    """

    # Create output directory if it doesn't exist
    try:
        dbutils.fs.mkdirs(OUTPUT_DIR)
        print(f"Output directory created or already exists: {OUTPUT_DIR}")
    except Exception as e:
        print(f"Warning: Could not create output directory: {e}")

    try:
        # Create environment with Compute Server parameters
        env = gp.Env(params=GUROBI_CONNECTION_PARAMS)

        # Create model
        model = gp.Model("databricks_gurobi_example", env=env)

        # Example: Simple linear programming problem
        # Maximize: 3x + 4y
        # Subject to: x + 2y <= 14
        #             3x - y >= 0
        #             x, y >= 0

        # Decision variables
        x = model.addVar(name="x", vtype=GRB.CONTINUOUS)
        y = model.addVar(name="y", vtype=GRB.CONTINUOUS)

        # Objective function
        model.setObjective(3*x + 4*y, GRB.MAXIMIZE)

        # Constraints
        model.addConstr(x + 2*y <= 14, "constraint1")
        model.addConstr(3*x - y >= 0, "constraint2")

        # Solve the model
        model.optimize()

        # Prepare results
        results = []
        results.append("Gurobi Optimization Results")
        results.append("=" * 30)

        # Print and collect results
        if model.status == GRB.OPTIMAL:
            results.append("Optimal solution found!")
            results.append(f"x = {x.X}")
            results.append(f"y = {y.X}")
            results.append(f"Objective value = {model.ObjVal}")
        else:
            results.append(f"Optimization failed with status: {model.status}")

        # Print to console
        for line in results:
            print(line)

        # Save to file in Databricks FileStore
        output_file = OUTPUT_DIR + "gurobi_results.txt"
        try:
            with open(output_file, "w") as f:
                f.write("\n".join(results))
            print(f"\nResults saved to: {output_file}")
        except Exception as e:
            print(f"Warning: Could not save results to file: {e}")

        # Clean up
        model.dispose()
        env.dispose()

    except gp.GurobiError as e:
        error_msg = f"Gurobi error: {e}"
        print(error_msg)
        # Try to save error to file
        try:
            with open(OUTPUT_DIR + "gurobi_error.txt", "w") as f:
                f.write(error_msg)
        except:
            pass
    except Exception as e:
        error_msg = f"Error: {e}"
        print(error_msg)
        # Try to save error to file
        try:
            with open(OUTPUT_DIR + "gurobi_error.txt", "w") as f:
                f.write(error_msg)
        except:
            pass

if __name__ == "__main__":
    print("Running Gurobi optimization on Databricks with Compute Server...")
    run_gurobi_optimization()
    print("Done.")