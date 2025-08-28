
from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict, Any
import time

Cardinality = Literal["1:N","N:M","1:1"]

class Attribute(BaseModel):
    name: str
    type: str = "string"
    nullable: bool = True
    notes: Optional[str] = None

class Entity(BaseModel):
    name: str
    attributes: List[Attribute] = Field(default_factory=list)

class Relationship(BaseModel):
    from_: str = Field(alias="from")
    to: str
    cardinality: Cardinality
    via: Optional[str] = None

class Query(BaseModel):
    name: str
    sql_ref: str
    intent: Literal["CRUD","REPORTING"]

class IndexRec(BaseModel):
    table: str
    columns: List[str]
    type: str = "btree"
    partial: bool = False

class MetadataKV(BaseModel):
    key: str
    value: str

class PerformanceMetrics(BaseModel):
    latency_ms: int = 0
    processing_ms: int = 0
    cost_unit: float = 0.0

class SupportingData(BaseModel):
    reference: str
    location: List[str] = Field(default_factory=list)
    id: str
    excerpt: str
    relevance: float = 0.0
    quality: float = 0.0
    method: Literal["rule_engine","stat_model","heuristic"] = "rule_engine"

class MainContent(BaseModel):
    entities: List[Entity] = Field(default_factory=list)
    relationships: List[Relationship] = Field(default_factory=list)
    ddl_bundle_ref: Optional[str] = None
    queries: List[Query] = Field(default_factory=list)
    indexes: List[IndexRec] = Field(default_factory=list)

class MainResponse(BaseModel):
    content: MainContent = Field(default_factory=MainContent)
    metadata: List[MetadataKV] = Field(default_factory=list)
    confidence_score: float = 0.6
    uncertainty_factors: List[str] = Field(default_factory=list)

class UnifiedResponse(BaseModel):
    primary_id: str
    main_response: MainResponse = Field(default_factory=MainResponse)
    supporting_data: List[SupportingData] = Field(default_factory=list)
    performance_metrics: PerformanceMetrics = Field(default_factory=PerformanceMetrics)
    system_metadata: Dict[str, Any] = Field(default_factory=lambda: {
        "model_info": "rule+heuristic v0.1",
        "strategy_info": "baseline",
        "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ')
    })
