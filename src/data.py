import pandas as pd

def load_demo_data():
    # Fictional labels and illustrative values. Not a directory of actual hospitals.
    hospitals = pd.DataFrame([
        {"hospital_id": "H1", "hospital_name": "Demo Hospital A (Anantapur)",
         "beds": 2, "icu": 1, "trauma": 1, "cardiac": 0},
        {"hospital_id": "H2", "hospital_name": "Demo Hospital B (Anantapur)",
         "beds": 2, "icu": 1, "trauma": 0, "cardiac": 1},
        {"hospital_id": "H3", "hospital_name": "Demo Hospital C (Anantapur)",
         "beds": 2, "icu": 0, "trauma": 1, "cardiac": 1},
    ])
    patients = pd.DataFrame([
        {"patient_id": "P001", "urgency": 5, "needs_icu": 1, "needs_trauma": 0,
         "needs_cardiac": 0, "location_zone": "North"},
        {"patient_id": "P002", "urgency": 5, "needs_icu": 0, "needs_trauma": 1,
         "needs_cardiac": 0, "location_zone": "Central"},
        {"patient_id": "P003", "urgency": 4, "needs_icu": 0, "needs_trauma": 0,
         "needs_cardiac": 1, "location_zone": "South"},
        {"patient_id": "P004", "urgency": 3, "needs_icu": 0, "needs_trauma": 0,
         "needs_cardiac": 0, "location_zone": "East"},
    ])
    return hospitals, patients
