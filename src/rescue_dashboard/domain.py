"""Course-derived filtering rules and validated, public record fields."""
from collections import Counter
from math import isfinite

PROFILES = {
    "all": {"label": "All animals"},
    "water": {"label": "Water rescue", "breeds": ("Labrador Retriever Mix", "Chesapeake Bay Retriever", "Newfoundland"), "sex": "Intact Female", "minimum": 26, "maximum": 156},
    "mountain": {"label": "Mountain / wilderness", "breeds": ("German Shepherd", "Alaskan Malamute", "Old English Sheepdog", "Siberian Husky", "Rottweiler"), "sex": "Intact Male", "minimum": 26, "maximum": 156},
    "tracking": {"label": "Disaster / tracking", "breeds": ("Doberman Pinscher", "German Shepherd", "Golden Retriever", "Bloodhound", "Rottweiler"), "sex": "Intact Male", "minimum": 20, "maximum": 300},
}
TEXT_FIELDS = {"animal_id": 40, "name": 80, "animal_type": 30, "breed": 100, "sex_upon_outcome": 40}
NUMBER_FIELDS = {"age_upon_outcome_in_weeks": (0, 2000), "location_lat": (-90, 90), "location_long": (-180, 180)}

def validate_animal(record):
    if not isinstance(record, dict):
        raise ValueError("Animal record must be a mapping.")
    clean = {}
    for key, maximum in TEXT_FIELDS.items():
        value = record.get(key)
        if not isinstance(value, str) or not value.strip() or len(value) > maximum:
            raise ValueError(f"Invalid {key}.")
        clean[key] = value.strip()
    for key, (minimum, maximum) in NUMBER_FIELDS.items():
        value = record.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or not minimum <= value <= maximum:
            raise ValueError(f"Invalid {key}.")
        clean[key] = float(value)
    return clean

def query_for(profile):
    if profile not in PROFILES:
        raise ValueError("Unknown rescue profile.")
    rule = PROFILES[profile]
    if profile == "all":
        return {}
    return {"animal_type": "Dog", "breed": {"$in": list(rule["breeds"])}, "sex_upon_outcome": rule["sex"], "age_upon_outcome_in_weeks": {"$gte": rule["minimum"], "$lte": rule["maximum"]}}

def matches(record, profile):
    query_for(profile)
    if profile == "all":
        return True
    rule = PROFILES[profile]
    return record["animal_type"] == "Dog" and record["breed"] in rule["breeds"] and record["sex_upon_outcome"] == rule["sex"] and rule["minimum"] <= record["age_upon_outcome_in_weeks"] <= rule["maximum"]

def breed_counts(records):
    return dict(sorted(Counter(row["breed"] for row in records).items()))

def selected_record(records, selected_ids):
    """Use stable IDs, never a displayed row index after sorting or filtering."""
    if not records:
        return None
    selected = set(selected_ids or [])
    return next((row for row in records if row["animal_id"] in selected), records[0])
