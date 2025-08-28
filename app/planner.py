# app/planner.py
import re
import uuid
from typing import Dict, Any
from .contracts import Entity, Attribute, Relationship

def parse_spec(text: str) -> Dict[str, Any]:
    # simple keyword heuristic parser for the 4-hour window
    t = text.lower()
    entities = []

    if "patient" in t:
        entities.append(Entity(name="patient", attributes=[
            Attribute(name="patient_id", type="uuid", nullable=False),
            Attribute(name="name", type="text", nullable=False),
            Attribute(name="dob", type="date", nullable=True),
        ]))

    if "provider" in t:
        entities.append(Entity(name="provider", attributes=[
            Attribute(name="provider_id", type="uuid", nullable=False),
            Attribute(name="name", type="text", nullable=False),
            Attribute(name="specialty", type="text", nullable=True),
        ]))

    if "appointment" in t:
        entities.append(Entity(name="appointment", attributes=[
            Attribute(name="appointment_id", type="uuid", nullable=False),
            Attribute(name="patient_id", type="uuid", nullable=False),
            Attribute(name="provider_id", type="uuid", nullable=False),
            Attribute(name="scheduled_at", type="timestamptz", nullable=False),
            Attribute(name="status", type="text", nullable=True),
        ]))

    relationships = []
    if any(e.name == "appointment" for e in entities):
        relationships.append(Relationship(**{
            "from": "appointment",
            "to": "patient",
            "cardinality": "N:1",
            "via": None
        }))
        relationships.append(Relationship(**{
            "from": "appointment",
            "to": "provider",
            "cardinality": "N:1",
            "via": None
        }))

    ambiguities = []
    if "status" in t and "enum" not in t:
        ambiguities.append("status enumeration not defined (e.g., scheduled/cancelled/completed)")

    return {
        "entities": [e.model_dump() for e in entities],
        "relationships": [r.model_dump(by_alias=True) for r in relationships],
        "ambiguities": ambiguities,
        "warnings": []
    }

def generate_schema(ir: Dict[str, Any]) -> Dict[str, Any]:
    ddl = []

    for entity in ir["entities"]:
        cols = []
        pk = None
        for attr in entity["attributes"]:
            col = f"{attr['name']} {attr['type'].upper()}"
            if not attr["nullable"]:
                col += " NOT NULL"
            cols.append(col)
            if attr["name"].endswith("_id"):
                pk = attr["name"]

        # add primary key if we detected an *_id field
        if pk:
            cols.append(f"PRIMARY KEY ({pk})")

        ddl.append(
            f"CREATE TABLE {entity['name']} (\n  " + ",\n  ".join(cols) + "\n);"
        )

    # add foreign keys for relationships
    for rel in ir.get("relationships", []):
        if rel["from"] == "appointment" and rel["to"] == "patient":
            ddl.append(
                "ALTER TABLE appointment ADD CONSTRAINT fk_patient FOREIGN KEY (patient_id) REFERENCES patient(patient_id);"
            )
        if rel["from"] == "appointment" and rel["to"] == "provider":
            ddl.append(
                "ALTER TABLE appointment ADD CONSTRAINT fk_provider FOREIGN KEY (provider_id) REFERENCES provider(provider_id);"
            )

    return {
        "plan_id": str(uuid.uuid4()),
        "ddl_bundle": "\n\n".join(ddl),
        "rationale": ["Converted IR into SQL schema with primary and foreign keys."],
        "quality": "draft",
        "queries": [],
        "indexes": []
    }
