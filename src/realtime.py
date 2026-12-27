"""Validation and dataframe adapters for real-time dashboard state."""
import pandas as pd

def optimizer_frames(hospitals: pd.DataFrame, patients: pd.DataFrame):
    """Convert persisted operational tables to the optimizer's expected schema."""
    h = hospitals.copy()
    p = patients[patients["status"] == "Waiting"].copy()
    if h.empty or p.empty:
        return h, p
    h["beds"] = (h["beds"].astype(int) - h["occupied_beds"].astype(int)).clip(lower=0)
    h["icu"] = (h["icu"].astype(int) - h["occupied_icu"].astype(int)).clip(lower=0)
    h = h[h["status"] == "Open"].copy()
    h = h[h["beds"] > 0].copy()
    return h.reset_index(drop=True), p.reset_index(drop=True)

def capacity_summary(hospitals: pd.DataFrame):
    if hospitals.empty:
        return {"beds_total":0,"beds_free":0,"icu_total":0,"icu_free":0,"occupancy":0.0}
    beds=int(hospitals["beds"].sum())
    occupied=int(hospitals["occupied_beds"].sum())
    icu=int(hospitals["icu"].sum())
    icu_occupied=int(hospitals["occupied_icu"].sum())
    return {"beds_total":beds,"beds_free":max(0,beds-occupied),
            "icu_total":icu,"icu_free":max(0,icu-icu_occupied),
            "occupancy":(occupied/beds*100) if beds else 0.0}
