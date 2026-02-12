# Required: gurobipy==10.0.3
import gurobipy as gp
from gurobipy import GRB

print("Gurobi version:", gp.gurobi.version())

# Create a simple model
model = gp.Model("test")

# Add variables
x = model.addVar(name="x", vtype=GRB.CONTINUOUS)
y = model.addVar(name="y", vtype=GRB.CONTINUOUS)

# Set objective: maximize x + 2y
model.setObjective(x + 2*y, GRB.MAXIMIZE)

# Add constraints
model.addConstr(x + y <= 10, "c1")
model.addConstr(2*x + y <= 15, "c2")
model.addConstr(x >= 0, "c3")
model.addConstr(y >= 0, "c4")

# Optimize
model.optimize()