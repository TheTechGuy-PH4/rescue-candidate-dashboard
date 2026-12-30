"""MongoDB CRUD and a read-only synthetic implementation with the same read interface."""
import json
import os
from pathlib import Path
from pymongo import MongoClient, ReturnDocument
from .domain import query_for, validate_animal

class DemoShelter:
    def __init__(self):
        records = json.loads((Path(__file__).parent / "data/demo_animals.json").read_text())
        self._records = [validate_animal(row) for row in records]
        if len({row["animal_id"] for row in self._records}) != len(self._records):
            raise ValueError("Demo animal IDs must be unique.")
    def read(self, profile="all"):
        from .domain import matches
        return [dict(row) for row in self._records if matches(row, profile)]
    def close(self):
        pass

class MongoShelter:
    def __init__(self, uri, database="AAC", collection="animals"):
        if not isinstance(uri, str) or not uri:
            raise ValueError("Set MONGODB_URI before selecting MongoDB mode.")
        self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        try:
            self.client.admin.command("ping")
        except Exception:
            self.client.close()
            raise
        self.collection = self.client[database][collection]
    @classmethod
    def from_env(cls):
        return cls(os.environ.get("MONGODB_URI"), os.environ.get("MONGODB_DATABASE", "AAC"), os.environ.get("MONGODB_COLLECTION", "animals"))
    def create(self, record):
        clean = validate_animal(record)
        self.collection.create_index("animal_id", unique=True)
        result = self.collection.insert_one(clean)
        return bool(result.acknowledged)
    def read(self, profile="all"):
        return [validate_animal(row) for row in self.collection.find(query_for(profile), {"_id": False}).sort("animal_id", 1).limit(10001)]
    def update(self, animal_id, changes):
        if not isinstance(animal_id, str) or not animal_id.strip() or not isinstance(changes, dict) or not changes:
            raise ValueError("An animal ID and nonempty changes are required.")
        if "animal_id" in changes or set(changes) - set(validate_animal_fields()):
            raise ValueError("Animal IDs are immutable; only known record fields can be updated.")
        current = self.collection.find_one({"animal_id": animal_id}, {"_id": False})
        if current is None:
            return None
        self.collection.create_index("animal_id", unique=True)
        clean = validate_animal({**current, **changes})
        return self.collection.find_one_and_update({"animal_id": animal_id}, {"$set": {key: clean[key] for key in changes}}, return_document=ReturnDocument.AFTER, projection={"_id": False})
    def delete(self, animal_id):
        if not isinstance(animal_id, str) or not animal_id.strip():
            raise ValueError("A nonempty animal ID is required.")
        self.collection.create_index("animal_id", unique=True)
        return self.collection.delete_one({"animal_id": animal_id}).deleted_count == 1
    def close(self):
        self.client.close()

def validate_animal_fields():
    from .domain import TEXT_FIELDS, NUMBER_FIELDS
    return set(TEXT_FIELDS) | set(NUMBER_FIELDS)
