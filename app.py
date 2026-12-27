import streamlit as st
import pandas as pd
from src.data import load_demo_data
from src.optimizer import solve_classical, solve_qaoa, build_cost_matrix
from src.live_store import initialize_store, get_hospitals, get_patients, get_events, add_patient, update_hospital, save_allocation, reset_demo
from src.realtime import optimizer_frames, capacity_summary

st.set_page_config(page_title="MediRoute-Q | Operations", page_icon="🚑", layout="wide")
demo_hospitals, demo_patients = load_demo_data()
initialize_store(demo_hospitals, demo_patients)

st.title("🚑 MediRoute-Q | Emergency Resource Operations")
st.caption("Persistent hospital-capacity monitoring and patient allocation research prototype")
st.warning(
    "IMPORTANT: This is a real-time demonstration workflow using fictional hospital records and "
    "operator-entered values. It is NOT connected to actual Anantapur hospitals, emergency services, "
    "ambulance GPS or live traffic. Do not enter identifiable patient data or use recommendations "
    "for real clinical decisions."
)

with st.sidebar:
    st.header("Operations controls")
    refresh_seconds = st.selectbox("Dashboard refresh", [5, 10, 30, 60], index=1)
    st.caption("Data is refreshed from the local SQLite database.")
    if st.button("↻ Refresh now", use_container_width=True):
        st.rerun()
    st.divider()
    mode = st.radio("Allocation engine", ["Classical baseline", "QAOA simulator", "Compare both"])
    urgency_weight = st.slider("Urgency importance", 1, 10, 8)
    distance_weight = st.slider("Distance importance", 1, 10, 4)

@st.fragment(run_every=refresh_seconds)
def live_overview():
    hospitals = get_hospitals()
    patients = get_patients()
    summary = capacity_summary(hospitals)
    a,b,c,d = st.columns(4)
    a.metric("Available beds", summary["beds_free"], f"of {summary['beds_total']} total")
    b.metric("Available ICU beds", summary["icu_free"], f"of {summary['icu_total']} total")
    c.metric("Bed occupancy", f"{summary['occupancy']:.1f}%")
    d.metric("Waiting requests", int((patients["status"] == "Waiting").sum()) if not patients.empty else 0)
    st.subheader("Hospital capacity — live database view")
    view = hospitals.copy()
    if not view.empty:
        view["Free beds"] = (view["beds"] - view["occupied_beds"]).clip(lower=0)
        view["Free ICU"] = (view["icu"] - view["occupied_icu"]).clip(lower=0)
        st.dataframe(view[["hospital_id","hospital_name","beds","occupied_beds","Free beds","icu","occupied_icu","Free ICU","status","updated_at"]],
                     use_container_width=True, hide_index=True)
        st.bar_chart(view.set_index("hospital_name")[["occupied_beds","beds"]])
    st.subheader("Emergency request queue")
    if patients.empty:
        st.info("No patient requests registered.")
    else:
        st.dataframe(patients, use_container_width=True, hide_index=True)
    st.subheader("Recent activity")
    events=get_events(12)
    if not events.empty:
        st.dataframe(events, use_container_width=True, hide_index=True)

live_overview()

st.divider()
left,right=st.columns(2)
with left:
    st.subheader("➕ Register emergency request")
    with st.form("patient_form", clear_on_submit=True):
        urgency=st.slider("Urgency level (1 = lower, 5 = highest)",1,5,3,key="new_urgency")
        zone=st.selectbox("Approximate location zone",["North","Central","South","East","West"])
        needs_icu=st.checkbox("Requires ICU")
        needs_trauma=st.checkbox("Requires trauma facility")
        needs_cardiac=st.checkbox("Requires cardiac facility")
        submitted=st.form_submit_button("Register request",type="primary",use_container_width=True)
        if submitted:
            pid=add_patient(urgency,needs_icu,needs_trauma,needs_cardiac,zone)
            st.success(f"Request {pid} saved to the operations database.")
            st.rerun()

with right:
    st.subheader("🏥 Update hospital capacity")
    current=get_hospitals()
    if not current.empty:
        with st.form("capacity_form"):
            chosen=st.selectbox("Hospital",current["hospital_id"].tolist(),
                                format_func=lambda x: current.loc[current.hospital_id==x,"hospital_name"].iloc[0])
            selected=current[current.hospital_id==chosen].iloc[0]
            occupied=st.number_input("Occupied beds",0,int(selected["beds"]),int(selected["occupied_beds"]))
            occupied_icu=st.number_input("Occupied ICU beds",0,int(selected["icu"]),int(selected["occupied_icu"]))
            status=st.selectbox("Operational status",["Open","Limited","Closed"])
            update=st.form_submit_button("Save capacity update",use_container_width=True)
            if update:
                update_hospital(chosen,occupied,occupied_icu,status)
                st.success("Hospital capacity updated.")
                st.rerun()

st.divider()
st.subheader("🧠 Allocate waiting requests")
st.caption("The allocation engine uses the remaining bed capacity and facility compatibility. Distances remain illustrative zone-based estimates.")
if st.button("Run allocation",type="primary",use_container_width=True):
    hospitals=get_hospitals()
    patients=get_patients()
    eligible_h, waiting=optimizer_frames(hospitals,patients)
    if waiting.empty:
        st.info("There are no waiting requests.")
    elif eligible_h.empty:
        st.error("No open hospital has available beds.")
    else:
        costs=build_cost_matrix(waiting,eligible_h,urgency_weight,distance_weight)
        results={}
        if mode in ("Classical baseline","Compare both"):
            with st.spinner("Solving classical allocation..."):
                results["Classical"]=solve_classical(waiting,eligible_h,costs)
        if mode in ("QAOA simulator","Compare both"):
            with st.spinner("Running QAOA on the local simulator..."):
                try:
                    results["QAOA simulator"]=solve_qaoa(waiting,eligible_h,costs)
                except Exception as exc:
                    st.error(f"QAOA execution failed: {exc}")
        successful={name:r for name,r in results.items() if r.get("status")=="success"}
        for name,result in results.items():
            st.markdown(f"**{name}**")
            if result.get("status")=="success":
                st.write(f"Objective: {result['objective']:.2f} | Runtime: {result['runtime_seconds']:.4f}s")
                st.dataframe(result["assignments"],use_container_width=True,hide_index=True)
                st.caption(result["execution_note"])
            else:
                st.error(result.get("message","No feasible assignment found."))
        if successful:
            chosen_name="Classical" if "Classical" in successful else next(iter(successful))
            st.info(f"Persisting the {chosen_name} feasible result as the operational assignment.")
            save_allocation(successful[chosen_name]["assignments"])
            st.success("Assignments saved. Hospital occupied-bed counts and the activity log have been updated.")
            st.rerun()
        if len(successful)>1:
            comparison=pd.DataFrame([{"Engine":name,"Objective":r["objective"],"Runtime (seconds)":r["runtime_seconds"]} for name,r in successful.items()])
            st.subheader("Optimizer comparison")
            st.dataframe(comparison,use_container_width=True,hide_index=True)
            st.bar_chart(comparison.set_index("Engine"))

st.divider()
with st.expander("Reset demonstration database"):
    st.warning("This permanently clears current demo requests, assignments and capacity edits, then restores the initial fictional dataset.")
    if st.button("Reset all demo data"):
        reset_demo(demo_hospitals,demo_patients)
        st.success("Demo data reset.")
        st.rerun()

st.caption("Research prototype only • SQLite persistence • QAOA runs on a local simulator, not quantum hardware.")
