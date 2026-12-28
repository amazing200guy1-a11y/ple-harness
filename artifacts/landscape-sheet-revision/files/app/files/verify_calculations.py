
frontage_lf = 4160
trees_per_20lf = 1
required_street_trees = frontage_lf / 20
current_street_trees = 58
increase_street_trees = required_street_trees - current_street_trees

entry_trees = 6
park_trees = 10
total_trees = required_street_trees + entry_trees + park_trees

gal_per_tree_yr = 2000
new_tree_demand_gal = total_trees * gal_per_tree_yr

gal_to_acft = 325851
new_tree_demand_acft = new_tree_demand_gal / gal_to_acft

current_total_demand_acft = 3.28
# Current tree demand in acft
current_tree_demand_gal = (current_street_trees + entry_trees + park_trees) * gal_per_tree_yr
current_tree_demand_acft = current_tree_demand_gal / gal_to_acft

# New total demand
new_total_demand_acft = current_total_demand_acft - current_tree_demand_acft + new_tree_demand_acft

print(f"Required Street Trees: {required_street_trees}")
print(f"Increase: {increase_street_trees}")
print(f"Total Trees: {total_trees}")
print(f"New Tree Demand (gal/yr): {new_tree_demand_gal}")
print(f"New Tree Demand (acft/yr): {new_tree_demand_acft}")
print(f"New Total Demand (acft/yr): {new_total_demand_acft}")
