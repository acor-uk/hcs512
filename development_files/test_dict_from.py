target_metrics = [
    "sq_project_key", 
    "component_key",
    "ncloc",
    "bugs",
    "vulnerabilities",
    "code_smells",
    "classes",
    "cognitive_complexity",
    "complexity",
    "sqale_index",
    "duplicated_blocks",
    "duplicated_lines_density",
    "maintainability_issues",
    "reliability_issues",
    "false_positive_issues",
    "id"
]

metrics = {}.fromkeys(target_metrics)

for metric in metrics:
    print(metric)