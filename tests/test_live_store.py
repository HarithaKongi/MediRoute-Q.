import pandas as pd
from src.realtime import capacity_summary, optimizer_frames

def test_capacity_summary():
    hospitals=pd.DataFrame([{"beds":10,"occupied_beds":7,"icu":2,"occupied_icu":1}])
    result=capacity_summary(hospitals)
    assert result["beds_free"] == 3
    assert result["icu_free"] == 1
    assert result["occupancy"] == 70.0

def test_optimizer_frames_uses_remaining_capacity():
    hospitals=pd.DataFrame([{"hospital_id":"H1","hospital_name":"Demo","beds":5,
      "occupied_beds":2,"icu":1,"occupied_icu":0,"trauma":1,"cardiac":1,"status":"Open"}])
    patients=pd.DataFrame([{"patient_id":"P1","urgency":5,"needs_icu":0,"needs_trauma":0,
      "needs_cardiac":0,"location_zone":"Central","status":"Waiting"}])
    h,p=optimizer_frames(hospitals,patients)
    assert int(h.iloc[0]["beds"]) == 3
    assert len(p) == 1
