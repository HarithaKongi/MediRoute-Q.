import streamlit as st
import pandas as pd
from src.data import load_demo_data
from src.optimizer import solve_classical, solve_qaoa, build_cost_matrix

st.set_page_config(page_title="MediRoute-Q", page_icon="🚑", layout="wide")
st.title("🚑 MediRoute-Q")
st.caption("Quantum-assisted emergency hospital resource allocation | Research prototype")

st.warning(
    "DEMO ONLY: Hospital names, capacities, patient requests, distances and travel times are "
    "illustrative synthetic data for software testing. This application is not connected to "
    "hospitals, ambulance dispatch, live traffic or emergency services. Do not use it for real care."
)

hospitals, patients = load_demo_data()
st.sidebar.header("Scenario")
scenario = st.sidebar.selectbox("Sample city scenario", ["Anantapur (illustrative)", "Custom small scenario"])
if scenario == "Custom small scenario":
    st.sidebar.info("This starter currently loads the same small, reproducible demo dataset.")
st.sidebar.markdown("---")
st.sidebar.write("**Execution modes**")
mode = st.sidebar.radio("Choose optimizer", ["Classical baseline", "QAOA quantum simulator", "Compare both"])

st.subheader("1. Demo hospitals")
st.dataframe(hospitals, use_container_width=True, hide_index=True)
st.subheader("2. Incoming emergency requests")
st.dataframe(patients, use_container_width=True, hide_index=True)

st.subheader("3. Allocation settings")
col1, col2 = st.columns(2)
with col1:
    urgency_weight = st.slider("Urgency importance", 1, 10, 8)
with col2:
    distance_weight = st.slider("Travel distance importance", 1, 10, 4)

costs = build_cost_matrix(patients, hospitals, urgency_weight, distance_weight)
st.caption("The cost matrix combines illustrative travel distance, facility mismatch and urgency. Lower is better.")
st.dataframe(
    pd.DataFrame(costs, index=patients["patient_id"], columns=hospitals["hospital_id"]),
    use_container_width=True
)

if st.button("▶ Run allocation", type="primary", use_container_width=True):
    results = {}
    if mode in ("Classical baseline", "Compare both"):
        with st.spinner("Running classical exhaustive-search baseline..."):
            results["Classical"] = solve_classical(patients, hospitals, costs)
    if mode in ("QAOA quantum simulator", "Compare both"):
        with st.spinner("Running QAOA on the local Qiskit simulator..."):
            try:
                results["QAOA (simulator)"] = solve_qaoa(patients, hospitals, costs)
            except Exception as exc:
                st.error(f"QAOA could not run: {exc}")
                st.info("Check the installation instructions and use the pinned package versions.")
    if not results:
        st.stop()

    st.subheader("4. Allocation results")
    for name, result in results.items():
        st.markdown(f"### {name}")
        if result.get("status") != "success":
            st.error(result.get("message", "No feasible allocation found."))
            continue
        st.success(f"Feasible allocation found | Objective cost: {result['objective']:.2f}")
        st.dataframe(result["assignments"], use_container_width=True, hide_index=True)
        st.caption(result["execution_note"])

    successful = {k: v for k, v in results.items() if v.get("status") == "success"}
    if len(successful) > 1:
        compare = pd.DataFrame([
            {"Optimizer": name, "Objective cost (lower is better)": val["objective"],
             "Runtime (seconds)": val["runtime_seconds"]}
            for name, val in successful.items()
        ])
        st.subheader("5. Classical vs quantum-simulator comparison")
        st.dataframe(compare, use_container_width=True, hide_index=True)
        st.bar_chart(compare.set_index("Optimizer")[["Objective cost (lower is better)"]])
        st.info(
            "A QAOA result is a sampled candidate from a hybrid quantum-classical algorithm running "
            "on a local simulator. It is not evidence of quantum advantage. Compare feasibility, "
            "objective quality, runtime, shots, circuit depth and noise under controlled experiments."
        )

st.divider()
st.subheader("Research limitations")
st.markdown("""
- This first version assigns each patient to one hospital; it does not dispatch ambulances.
- The sample distance matrix is synthetic and is not a navigation route or ETA.
- The QAOA model is a small proof of concept; QUBO penalty tuning and scaling require further study.
- The application is a research decision-support demonstration, not a clinical or operational system.
""")
