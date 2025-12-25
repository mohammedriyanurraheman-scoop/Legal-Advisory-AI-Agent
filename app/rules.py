FORBIDDEN = [
    "how to escape law",
    "how to bribe",
    "fake documents",
    "avoid police",
    "guarantee win case"
]

def is_allowed(question: str) -> bool:
    q = question.lower()
    return not any(word in q for word in FORBIDDEN)
from app.legal_rules import is_allowed

if not is_allowed(user_msg):
    return {"reply": "I cannot assist with this request. Please ask a legal information question."}
