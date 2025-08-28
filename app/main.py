
from fastapi import FastAPI, UploadFile, Form
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uuid, time
from .contracts import UnifiedResponse, MainResponse, MainContent, MetadataKV, SupportingData, PerformanceMetrics
from . import planner, executor, eval as evalmod
from fastapi import FastAPI, Request
from app import planner

app = FastAPI(title="AI DB Designer", version="0.1.0")

class ParseIn(BaseModel):
    text: str
    options: Optional[Dict[str, Any]] = None

class GenerateIn(BaseModel):
    spec_id: Optional[str] = None
    text: Optional[str] = None
    targets: Optional[Dict[str, Any]] = None

class ApplyIn(BaseModel):
    plan_id: str
    environment: str = "dev"
    dry_run: bool = False
    approvals: Optional[List[str]] = None
    backup: bool = False
    ddl_bundle: Optional[str] = None

class QueryIn(BaseModel):
    plan_id: str
    intents: List[str]
    limits: Optional[Dict[str, Any]] = None

@app.get("/health")
def health():
    return {"status": "ok", "uptime_s": time.time()}

@app.get("/metrics")
def metrics():
    # Prometheus plaintext is expected; this is a simple JSON fallback.
    return {"ai_db_designer_uptime": int(time.time()), "requests_total": 1}

@app.post("/spec/parse")
def spec_parse(body: ParseIn):
    ir = planner.parse_spec(body.text)
    res = {
        "spec_id": str(uuid.uuid4()),
        "ir": ir,
        "ambiguities": ir.get("ambiguities", []),
        "warnings": ir.get("warnings", [])
    }
    return res

@app.post("/schema/generate")
def schema_generate(body: GenerateIn):
    if not (body.spec_id or body.text):
        return {"error": "SPEC_NOT_FOUND", "detail": "Provide spec_id or text"}
    ir = planner.parse_spec(body.text or "")
    gen = planner.generate_schema(ir)
    unified = UnifiedResponse(
        primary_id=gen["plan_id"],
        main_response=MainResponse(
            content=MainContent(
                entities=[],
                relationships=[],
                ddl_bundle_ref="memory",
                queries=[],
                indexes=[]
            ),
            metadata=[MetadataKV(key="rationale", value=v) for v in gen.get("rationale", [])],
            confidence_score=0.7,
            uncertainty_factors=["ambiguous_cardinality"]
        ),
        performance_metrics=PerformanceMetrics(latency_ms=120, processing_ms=100, cost_unit=0.02),
        supporting_data=[SupportingData(reference="spec", location=["section:input"], id=str(uuid.uuid4()), excerpt="baseline parse", relevance=0.5, quality=0.8)]
    )
    unified.main_response.content.queries = gen.get("queries", [])
    unified.main_response.content.indexes = gen.get("indexes", [])
    return {"plan_id": gen["plan_id"], "ddl_bundle": gen["ddl_bundle"], "rationale": gen["rationale"], "quality": gen["quality"]}

@app.post("/schema/apply")
def schema_apply(body: ApplyIn):
    ddl = body.ddl_bundle or ""
    if not ddl:
        return {"error": "APPLY_FAILED", "detail": "ddl_bundle required for demo apply"}
    result = executor.apply_schema(ddl, dry_run=body.dry_run)
    return result

@app.post("/query/generate")
def query_generate(body: QueryIn):
    # Placeholder: echo intents into named queries and return sane index set
    queries = [{"name": intent, "sql": f"-- SQL for {intent} (placeholder)"} for intent in body.intents]
    indexes = [{"table": "appointment", "columns": ["patient_id", "scheduled_at"], "type": "btree", "partial": False}]
    explains = [{"name": q["name"], "plan": "EXPLAIN output placeholder"} for q in queries]
    return {"queries": queries, "indexes": indexes, "explains": explains}
