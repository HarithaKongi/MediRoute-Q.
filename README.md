# MediRoute-Q

Quantum-assisted emergency hospital resource allocation prototype using Python, Streamlit, and Qiskit.

> **Research/demo only:** This application uses synthetic data. It is not a clinical decision-support system, live hospital-capacity feed, or emergency dispatch service. Do not use it for real patient-care decisions.

## Features
- Streamlit dashboard for synthetic patients and hospitals.
- Capacity- and facility-aware patient-to-hospital assignment.
- Classical optimization baseline and QAOA simulation comparison.
- Adjustable urgency and travel-distance weights.
- Unit tests for assignment constraints.

## Setup (Windows)
Python 3.11 is recommended.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501`.

## Quantum execution note
The QAOA option runs on a local simulator. It does not submit jobs to IBM Quantum hardware. Hardware execution would require separate account configuration and explicit job submission.

## Data and limitations
All included hospitals, patients, capacities, requirements, zones, and distances are fictional illustrative data for software demonstration. Real travel times, live bed availability, triage protocols, and clinical validation are not included.

## Tests
```powershell
python -m pytest -q
```

## Project structure
```text
MediRoute-Q/
├── app.py
├── src/
│   ├── __init__.py
│   ├── data.py
│   └── optimizer.py
├── tests/
│   └── test_optimizer.py
├── docs/
│   └── PROJECT_SCOPE.md
├── requirements.txt
└── .gitignore
```
