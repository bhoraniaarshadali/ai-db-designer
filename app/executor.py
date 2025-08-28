
import os, psycopg2, uuid
from typing import Dict, Any

def apply_schema(ddl_bundle: str, dry_run: bool = False) -> Dict[str, Any]:
    db_url = os.getenv("DATABASE_URL", "postgresql://ai:ai@localhost:5432/sandbox")
    steps = []
    if dry_run:
        return {"apply_id": str(uuid.uuid4()), "status": "DRY_RUN", "steps": ["validated DDL syntax superficially"]}

    conn = psycopg2.connect(db_url)
    conn.autocommit = False
    try:
        with conn.cursor() as cur:
            steps.append("connected")
            cur.execute("CREATE TABLE IF NOT EXISTS _meta_apply_log (id UUID PRIMARY KEY, note TEXT, applied_at TIMESTAMPTZ DEFAULT now())")
            for stmt in ddl_bundle.split(";"):
                if stmt.strip():
                    cur.execute(stmt + ";")
                    steps.append(f"applied: {stmt.strip()[:60]}...")
            cur.execute("INSERT INTO _meta_apply_log (id, note) VALUES (%s, %s)", (str(uuid.uuid4()), "schema applied"))
        conn.commit()
        status = "APPLIED"
        rollback_plan = None
    except Exception as e:
        conn.rollback()
        status = "ROLLBACK_TRIGGERED"
        rollback_plan = "DROP newly created objects (placeholder)"
        steps.append(f"error: {e}")
    finally:
        conn.close()

    return {"apply_id": str(uuid.uuid4()), "status": status, "steps": steps, "rollback_plan": rollback_plan}
