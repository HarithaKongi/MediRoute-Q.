# MediRoute-Q

**Real-time hospital resource monitoring and emergency patient allocation research prototype** using Python, Streamlit, SQLite, classical optimization and Qiskit QAOA simulation.

> **Safety and data notice:** The included hospital names, capacities and starter patient records are fictional. The app supports live operator-entered updates persisted in SQLite, but it is not connected to actual Anantapur hospitals, ambulance dispatch, traffic feeds or emergency services. Do not enter identifiable patient information or use the output for clinical decisions.

## Implemented capabilities
- Persistent SQLite database for hospitals, incoming requests, allocation status and audit-style activity events.
- Auto-refreshing Streamlit operations dashboard.
- Emergency request intake with urgency and facility requirements.
- Operator updates to hospital bed/ICU occupancy and operating status.
- Allocation against remaining bed and ICU capacity, with facility compatibility constraints.
- Classical baseline and QAOA simulator comparison.
- Allocation results persist to the database and update remaining bed capacity.
- Unit tests for live capacity and optimizer data adapters.

## Run locally (Windows PowerShell)
Python 3.11 is recommended.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m pytest -q
streamlit run app.py
```

Open http://localhost:8501. The SQLite database is created at `data/mediroute.db` on first run. Set `MEDIROUTE_DB` to use another database path.

## How to demo
1. Open the dashboard and inspect the initial fictional hospital capacity.
2. Register a new emergency request with a zone and clinical resource flags (do not enter names or personal details).
3. Update a hospital's occupied beds, ICU occupancy or status.
4. Run the classical allocation first. The app considers remaining capacity and persists successful assignments.
5. Compare with QAOA simulator as an experimental research option. QAOA runs locally on Aer simulator, not IBM quantum hardware.

## Deployment
A Streamlit deployment can host the UI, but its local filesystem may be ephemeral and may not be suitable for shared multi-instance operation. For a persistent multi-user deployment, configure a managed PostgreSQL database and set up authentication, authorization, TLS, secrets, backups and audit retention. Do not deploy this as an emergency-care system.

## Production integration required
This repository does **not** contain verified live hospital feeds. Real deployment requires signed data-sharing agreements and documented APIs from participating hospitals, authenticated integration adapters, data freshness/health monitoring, role-based access, security and privacy reviews, validated routing/traffic inputs, clinical governance and independent safety testing.

See [docs/REALTIME_ARCHITECTURE.md](docs/REALTIME_ARCHITECTURE.md) for the architecture and limitations.
