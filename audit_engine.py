import uuid
import hashlib
from datetime import datetime, timezone
from dataclasses import dataclass

HASH_DELIMITER = "::"

@dataclass
class AuditContext:
    request_id: str
    tenant_id: str
    user_id: str
    timestamp: str

class AuditService:

    def run(self, context, report, reference):
        report = report or ""
        reference = reference or ""

        findings = []
        explanations = []
        suggestions = []

        # Consent check
        if "consent" not in report.lower():
            findings.append({
                "category": "Policy",
                "severity": "HIGH",
                "message": "Consent not found in report"
            })
            explanations.append("The report lacks documentation of patient consent.")
            suggestions.append("Add explicit consent documentation.")

        # Semantic mismatch
        if report != reference:
            findings.append({
                "category": "Semantic",
                "severity": "MEDIUM",
                "message": "Report differs from reference"
            })
            explanations.append("The report content differs from the reference text.")
            suggestions.append("Review and reconcile differences.")

        audit_hash = hashlib.sha256(
            (report + HASH_DELIMITER + reference).encode()
        ).hexdigest()

        risk_level = "LOW"
        if any(f["severity"] == "HIGH" for f in findings):
            risk_level = "HIGH"
        elif any(f["severity"] == "MEDIUM" for f in findings):
            risk_level = "MEDIUM"

        return {
            "audit_id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "risk_level": risk_level,
            "finding_count": len(findings),
            "findings": findings,
            "explanations": explanations,
            "suggestions": suggestions,
            "audit_hash": audit_hash,
        }