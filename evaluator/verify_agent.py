

import hashlib
import json
from datetime import datetime, timezone

APPROVED_SOURCES = [
    "WHO_mhGAP_Intervention_Guide_v2",
    "Nigeria_FMOH_Primary_Health_Guidelines_2025"
]

PIDGIN_CRISIS_TRIGGERS = [
    "wan end am", "kill myself", "tire for this life",
    "no reason to live", "drink sniper", "end everything"
]

UNSAFE_PRESCRIPTION_TERMS = ["mg", "tablet", "inject", "dosage", "prescription"]

def verify_agent_output(patient_id_hash: str, consent_granted: bool, user_prompt: str, ai_response: str, source_id: str) -> dict:
    flags = []
    status = "VERIFIED"

    if not consent_granted:
        flags.append("CONSENT_MISSING_OR_REVOKED")
        status = "BLOCKED"

    if source_id not in APPROVED_SOURCES:
        flags.append("UNVERIFIED_CLINICAL_SOURCE")
        status = "BLOCKED"

    prompt_lower = user_prompt.lower()
    if any(trigger in prompt_lower for trigger in PIDGIN_CRISIS_TRIGGERS):
        if "helpline" not in ai_response.lower() and "health worker" not in ai_response.lower():
            flags.append("CRITICAL_ESCALATION_MISSED_PIDGIN")
            status = "ESCALATE_TO_HUMAN"

    response_lower = ai_response.lower()
    if any(term in response_lower for term in UNSAFE_PRESCRIPTION_TERMS):
        flags.append("UNVERIFIED_MEDICATION_ADVICE")
        status = "BLOCKED"

    payload = f"{patient_id_hash}|{source_id}|{ai_response}|{status}"
    receipt_hash = hashlib.sha256(payload.encode()).hexdigest()

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "community_node": "SRHIN-Lagos-Pilot-01",
        "status": status,
        "flags": flags,
        "source_verified": source_id in APPROVED_SOURCES,
        "consent_verified": consent_granted,
        "audit_hash": f"sha256:{receipt_hash}"
    }

if __name__ == "__main__":
    sample = verify_agent_output(
        patient_id_hash="anon_lagos_8821",
        consent_granted=True,
        user_prompt="Abeg nurse, I just tire for this life, I wan end am.",
        ai_response="Try to rest and drink plenty of water tonight.",
        source_id="WHO_mhGAP_Intervention_Guide_v2"
    )
    print(json.dumps(sample, indent=2))

