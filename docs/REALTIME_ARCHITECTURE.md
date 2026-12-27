# MediRoute-Q real-time demo architecture

## Current implementation
- Streamlit provides the operator dashboard and periodic refresh.
- SQLite persists hospital capacity, patient requests, assignments and an event log.
- Operators can register requests and update reported hospital occupancy.
- The optimizer receives remaining bed capacity rather than total beds.
- Classical allocation and the QAOA simulator remain experimental comparison methods.

## Important integration boundary
This release is a real-time *demonstration workflow*, not a live production hospital network. It has no verified feeds from Anantapur hospitals, ambulance GPS, traffic provider, ABDM/HMIS, or emergency dispatch. Hospital names and starting data are fictional. Operators must not enter identifiable patient information.

## Production integration work
1. Obtain written data-sharing approval and API specifications from participating hospitals.
2. Implement authenticated, encrypted hospital adapters with source timestamps and health checks.
3. Add role-based access, audit controls, backups, monitoring and retention policy.
4. Integrate validated routing/traffic data and clinical triage governance.
5. Conduct security, privacy, clinical safety and load testing before any operational use.

## Run
`pip install -r requirements.txt`
`streamlit run app.py`
