from itertools import product
from time import perf_counter
import numpy as np
import pandas as pd

FACILITY_FIELDS = [
    ("needs_icu", "icu"),
    ("needs_trauma", "trauma"),
    ("needs_cardiac", "cardiac"),
]

def build_cost_matrix(patients, hospitals, urgency_weight=8, distance_weight=4):
    # Synthetic zone-to-hospital distances in km-equivalent units for demo only.
    zone_distance = {
        "North": [4.0, 8.0, 11.0],
        "Central": [6.0, 5.0, 7.0],
        "South": [10.0, 7.0, 4.0],
        "East": [7.0, 9.0, 6.0],
    }
    costs = np.zeros((len(patients), len(hospitals)), dtype=float)
    for i, (_, patient) in enumerate(patients.iterrows()):
        distances = zone_distance.get(patient["location_zone"], [8.0] * len(hospitals))
        for j, (_, hospital) in enumerate(hospitals.iterrows()):
            mismatch = 0
            for p_field, h_field in FACILITY_FIELDS:
                if int(patient[p_field]) and not int(hospital[h_field]):
                    mismatch += 1000
            urgency_factor = float(patient["urgency"]) / 5.0
            costs[i, j] = distance_weight * distances[j] - 0.1 * urgency_weight * urgency_factor + mismatch
    return costs

def is_compatible(patient, hospital):
    return all(
        not int(patient[p_field]) or int(hospital[h_field])
        for p_field, h_field in FACILITY_FIELDS
    )

def _assignment_frame(assignments, patients, hospitals, costs):
    rows = []
    for i, j in enumerate(assignments):
        rows.append({
            "Patient": patients.iloc[i]["patient_id"],
            "Urgency (1-5)": int(patients.iloc[i]["urgency"]),
            "Assigned hospital": hospitals.iloc[j]["hospital_name"],
            "Hospital ID": hospitals.iloc[j]["hospital_id"],
            "Illustrative cost": round(float(costs[i, j]), 2),
        })
    return pd.DataFrame(rows)

def solve_classical(patients, hospitals, costs):
    start = perf_counter()
    n, m = costs.shape
    best = None
    best_cost = float("inf")
    for assignment in product(range(m), repeat=n):
        counts = [assignment.count(j) for j in range(m)]
        if any(counts[j] > int(hospitals.iloc[j]["beds"]) for j in range(m)):
            continue
        if any(sum(1 for i, assigned_j in enumerate(assignment)
                   if assigned_j == j and int(patients.iloc[i]["needs_icu"])) > int(hospitals.iloc[j]["icu"])
               for j in range(m)):
            continue
        if any(not is_compatible(patients.iloc[i], hospitals.iloc[j]) for i, j in enumerate(assignment)):
            continue
        objective = sum(float(costs[i, j]) for i, j in enumerate(assignment))
        if objective < best_cost:
            best_cost, best = objective, assignment
    runtime = perf_counter() - start
    if best is None:
        return {"status": "infeasible", "message": "No assignment satisfies capacity and facility constraints."}
    return {
        "status": "success",
        "objective": best_cost,
        "assignments": _assignment_frame(best, patients, hospitals, costs),
        "runtime_seconds": runtime,
        "execution_note": "Classical exhaustive enumeration; exact for this small demo instance."
    }

def solve_qaoa(patients, hospitals, costs, reps=1, shots=1024):
    """
    Small binary assignment model:
      - each patient assigned to exactly one hospital
      - hospital capacity not exceeded
      - incompatible patient/hospital pairs prohibited
      - assignment cost minimized

    QAOA is executed on a local Qiskit simulator, not IBM Quantum hardware.
    """
    start = perf_counter()
    from qiskit_optimization import QuadraticProgram
    from qiskit_optimization.algorithms import MinimumEigenOptimizer
    from qiskit_algorithms import QAOA
    from qiskit_algorithms.optimizers import COBYLA
    from qiskit_aer.primitives import Sampler

    n, m = costs.shape
    qp = QuadraticProgram("MediRouteQ_Hospital_Allocation")
    for i in range(n):
        for j in range(m):
            qp.binary_var(name=f"x_{i}_{j}")

    for i in range(n):
        qp.linear_constraint(
            linear={f"x_{i}_{j}": 1 for j in range(m)},
            sense="==", rhs=1, name=f"patient_{i}_one_hospital"
        )

    for j in range(m):
        qp.linear_constraint(
            linear={f"x_{i}_{j}": 1 for i in range(n)},
            sense="<=", rhs=int(hospitals.iloc[j]["beds"]), name=f"hospital_{j}_capacity"
        )
        qp.linear_constraint(
            linear={f"x_{i}_{j}": int(patients.iloc[i]["needs_icu"]) for i in range(n)},
            sense="<=", rhs=int(hospitals.iloc[j]["icu"]), name=f"hospital_{j}_icu_capacity"
        )

    for i in range(n):
        for j in range(m):
            if not is_compatible(patients.iloc[i], hospitals.iloc[j]):
                qp.linear_constraint(
                    linear={f"x_{i}_{j}": 1},
                    sense="==", rhs=0, name=f"incompatible_{i}_{j}"
                )

    qp.minimize(linear={
        f"x_{i}_{j}": float(costs[i, j])
        for i in range(n) for j in range(m)
    })

    sampler = Sampler(options={"shots": shots})
    qaoa = QAOA(sampler=sampler, optimizer=COBYLA(maxiter=60), reps=reps)
    result = MinimumEigenOptimizer(qaoa).solve(qp)
    runtime = perf_counter() - start

    if result.x is None or "SUCCESS" not in str(result.status).upper():
        return {"status": "infeasible", "message": f"QAOA did not return a feasible solution: {result.status}"}

    x = np.asarray(result.x)
    assignment = []
    for i in range(n):
        chosen = [j for j in range(m) if x[qp.get_variable_index(f"x_{i}_{j}")] > 0.5]
        if len(chosen) != 1:
            return {"status": "infeasible", "message": "QAOA sample was not a valid one-hospital-per-patient assignment."}
        assignment.append(chosen[0])

    counts = [assignment.count(j) for j in range(m)]
    if any(counts[j] > int(hospitals.iloc[j]["beds"]) for j in range(m)):
        return {"status": "infeasible", "message": "Returned candidate failed independent bed-capacity validation."}
    if any(sum(1 for i, assigned_j in enumerate(assignment)
               if assigned_j == j and int(patients.iloc[i]["needs_icu"])) > int(hospitals.iloc[j]["icu"])
           for j in range(m)):
        return {"status": "infeasible", "message": "Returned candidate failed independent ICU-capacity validation."}
    if any(not is_compatible(patients.iloc[i], hospitals.iloc[j]) for i, j in enumerate(assignment)):
        return {"status": "infeasible", "message": "Returned candidate failed facility validation."}

    objective = sum(float(costs[i, j]) for i, j in enumerate(assignment))
    return {
        "status": "success",
        "objective": objective,
        "assignments": _assignment_frame(assignment, patients, hospitals, costs),
        "runtime_seconds": runtime,
        "execution_note": f"QAOA using Qiskit's local Aer Sampler; reps={reps}, shots={shots}. Not real quantum hardware."
    }
