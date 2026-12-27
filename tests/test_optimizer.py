from src.data import load_demo_data
from src.optimizer import build_cost_matrix, solve_classical

def test_classical_allocation_is_feasible():
    hospitals, patients = load_demo_data()
    costs = build_cost_matrix(patients, hospitals)
    result = solve_classical(patients, hospitals, costs)
    assert result["status"] == "success"
    assert len(result["assignments"]) == len(patients)
    assert result["assignments"]["Patient"].nunique() == len(patients)
