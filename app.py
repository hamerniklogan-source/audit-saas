from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from audit_engine import AuditService, AuditContext
from database import SessionLocal, AuditRecord

import json
import uuid
from datetime import datetime, timezone

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

service = AuditService()

class AuditRequest(BaseModel):
    report: str
    reference: str

@app.post("/run-audit")
def run_audit(req: AuditRequest):
    context = AuditContext(
        request_id=str(uuid.uuid4()),
        tenant_id="web_ui",
        user_id="manual",
        timestamp=datetime.now(timezone.utc).isoformat(),
    )

    result = service.run(context, req.report, req.reference)

    db = SessionLocal()
    record = AuditRecord(
        audit_id=result["audit_id"],
        timestamp=result["timestamp"],
        report=req.report,
        reference=req.reference,
        result=json.dumps(result),
    )
    db.add(record)
    db.commit()
    db.close()

    return result

@app.post("/upload-audit")
async def upload_audit(file: UploadFile = File(...)):
    content = await file.read()
    text = content.decode("utf-8")

    context = AuditContext(
        request_id=str(uuid.uuid4()),
        tenant_id="web_ui",
        user_id="upload",
        timestamp=datetime.now(timezone.utc).isoformat(),
    )

    result = service.run(context, text, text)

    db = SessionLocal()
    record = AuditRecord(
        audit_id=result["audit_id"],
        timestamp=result["timestamp"],
        report=text,
        reference=text,
        result=json.dumps(result),
    )
    db.add(record)
    db.commit()
    db.close()

    return result

@app.get("/history")
def get_history():
    db = SessionLocal()
    records = db.query(AuditRecord).all()

    history = []
    for r in records:
        history.append({
            "audit_id": r.audit_id,
            "timestamp": r.timestamp,
            "report": r.report
        })

    db.close()
    return history
@app.get("/audit/{audit_id}")
def get_audit(audit_id: str):
    db = SessionLocal()
    record = db.query(AuditRecord).filter(AuditRecord.audit_id == audit_id).first()
    db.close()

    if not record:
        return {"error": "Not found"}

    return json.loads(record.result)

    return [
        {
            "audit_id": r.audit_id,
            "timestamp": r.timestamp,
            "report": r.report,
        }
        for r in records
    ]