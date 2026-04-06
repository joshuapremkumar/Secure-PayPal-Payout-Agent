"""
AI PayPal Payout Agent - Core Service Layer

Features:
- AI-powered natural language parsing
- Risk classification engine
- Step-up authentication (MFA)
- RBAC permission checks
"""

import os
import re
import random
import string
import logging
from datetime import datetime
from typing import Dict, Optional, Tuple

# Configure logging
logging.basicConfig(
    filename="payout.log",
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
)


def log_payout(user_role: str, amount: str, receiver: str, status: str):
    """Log payout action to file"""
    logging.info(
        f"role={user_role} | amount={amount} | receiver={receiver} | status={status}"
    )


# ===== EXCEPTIONS =====
class UnauthorizedError(Exception):
    pass


class MfaError(Exception):
    pass


# ===== STEP-UP AUTHENTICATION (MFA) =====
def require_mfa(token: str) -> dict:
    """
    Validate MFA token for step-up authentication.

    This simulates an external identity provider (like Auth0 Guardian).
    In production, this would verify against a real MFA service.

    Args:
        token: MFA verification token

    Returns:
        dict with verification result
    """
    print(f"   MFA Validation: Checking token...")

    if token == "valid_token":
        print(f"   MFA Validation: ✅ Token verified")
        return {"verified": True, "method": "simulated"}

    print(f"   MFA Validation: ❌ Invalid token")
    return {"verified": False, "error": "Invalid MFA token"}


# ===== RISK ENGINE =====
def classify_risk(action: str, amount: str) -> dict:
    """
    Classify risk level for an action based on amount.

    Risk Levels:
    - LOW: < $50 (no additional verification needed)
    - MEDIUM: $50-$100 (confirmation required)
    - HIGH: > $100 (MFA step-up required)

    Args:
        action: The action being performed
        amount: The amount as string

    Returns:
        dict with risk_level, requires_mfa, requires_confirmation
    """
    print(f"   Risk Engine: Analyzing {action} for ${amount}...")

    try:
        amt = float(amount)
    except ValueError:
        print(f"   Risk Engine: Invalid amount, defaulting to MEDIUM")
        return {
            "risk_level": "MEDIUM",
            "requires_mfa": False,
            "requires_confirmation": True,
        }

    if amt < 50:
        print(f"   Risk Engine: ✅ LOW risk (< $50)")
        return {
            "risk_level": "LOW",
            "requires_mfa": False,
            "requires_confirmation": False,
        }
    elif amt <= 100:
        print(f"   Risk Engine: ⚠️  MEDIUM risk ($50-$100)")
        return {
            "risk_level": "MEDIUM",
            "requires_mfa": False,
            "requires_confirmation": True,
        }
    else:
        print(f"   Risk Engine: 🔴 HIGH risk (> $100) - MFA required")
        return {
            "risk_level": "HIGH",
            "requires_mfa": True,
            "requires_confirmation": True,
        }


# ===== AI AGENT LAYER =====
def agent_decide_action(user_input: str) -> dict:
    """
    Parse natural language input and extract payout parameters.

    This is a simulated AI agent that:
    1. Detects user intent (payout)
    2. Extracts amount using regex
    3. Extracts receiver email using regex

    Supported formats:
    - "Pay $10 to john@email.com"
    - "Send 25 dollars to test@gmail.com"
    - "Transfer $100 user@domain.com"
    - "pay 50 to someone@email.com"

    Args:
        user_input: Natural language command

    Returns:
        dict with action, amount, receiver, or error
    """
    print(f"\n   {'=' * 40}")
    print(f"   🤖 AI AGENT - NATURAL LANGUAGE PARSING")
    print(f"   {'=' * 40}")
    print(f"   Input: '{user_input}'")

    user_input_lower = user_input.lower()

    # Intent Detection
    payout_keywords = ["pay", "send", "transfer", "payout", "remit"]
    has_payout_intent = any(keyword in user_input_lower for keyword in payout_keywords)

    if has_payout_intent:
        print(f"   Intent Detection: ✅ PAYOUT intent recognized")
    else:
        print(f"   Intent Detection: ❌ No payout intent found")
        return {
            "error": "No payout intent detected. Try: 'Pay $10 to email@example.com'"
        }

    # Amount Extraction
    # Matches: $10, 10.00, $10.50, 100
    amount_patterns = [
        r"\$(\d+\.?\d*)",  # $10 or $10.50
        r"(\d+\.?\d*)\s*(?:dollars?|usd)",  # 10 dollars or 10 USD
        r"(?:amount|send|pay)\s*\$?(\d+\.?\d*)",  # amount $10
    ]

    amount = None
    for pattern in amount_patterns:
        match = re.search(pattern, user_input_lower)
        if match:
            amount = match.group(1)
            break

    if amount:
        print(f"   Amount Extraction: ✅ ${amount}")
    else:
        print(f"   Amount Extraction: ❌ Not found")
        return {
            "error": "Could not extract amount. Try: 'Pay $10 to email@example.com'"
        }

    # Email Extraction
    email_pattern = r"[\w\.-]+@[\w\.-]+\.\w+"
    email_match = re.search(email_pattern, user_input)

    if email_match:
        email = email_match.group(0)
        print(f"   Email Extraction: ✅ {email}")
    else:
        print(f"   Email Extraction: ❌ Not found")
        return {
            "error": "Could not extract receiver email. Try: 'Pay $10 to email@example.com'"
        }

    print(f"   {'=' * 40}")
    print(f"   AI Agent: ✅ Parsing successful")
    print(f"   {'=' * 40}")

    return {
        "action": "payout",
        "amount": amount,
        "receiver": email,
    }


# ===== PERMISSION CHECKS =====
def check_permission(user_role: str, action: str) -> bool:
    """
    Check if user role has permission to perform the action.

    Args:
        user_role: The role of the user
        action: The action to perform

    Returns:
        True if allowed, raises UnauthorizedError if not
    """
    print(f"   Permission Check: {user_role} requesting {action}")

    role_permissions = {
        "admin": ["execute_payout", "view_logs", "manage_users"],
        "user": [],
        "viewer": ["view_logs"],
    }

    allowed = role_permissions.get(user_role, [])

    if action in allowed:
        print(f"   Permission Check: ✅ Allowed")
        return True

    print(f"   Permission Check: ❌ Denied")
    raise UnauthorizedError(f"Permission denied: '{user_role}' role cannot {action}")


# ===== PAYOUT EXECUTION =====
def execute_payout(
    amount: str,
    receiver_email: str,
    user_role: str,
    token: Optional[str] = None,
    requires_mfa: bool = False,
) -> dict:
    """
    Execute a PayPal payout to a single recipient.

    This is a simplified version that returns mock data.
    In production, this would integrate with PayPal API.

    Args:
        amount: Payout amount (e.g., "1.00")
        receiver_email: PayPal email of the recipient
        user_role: Role of the user requesting the payout
        token: Identity provider token for step-up authentication
        requires_mfa: Whether MFA is required for this action

    Returns:
        dict with 'batch_id' and 'status' on success, or 'error' on failure
    """
    print(f"\n   {'=' * 40}")
    print(f"   💰 PAYOUT EXECUTION")
    print(f"   {'=' * 40}")
    print(f"   Amount: ${amount}")
    print(f"   Receiver: {receiver_email}")
    print(f"   Role: {user_role}")

    # Check permission
    check_permission(user_role, "execute_payout")

    # MFA check for high-risk transactions
    if requires_mfa:
        if not token:
            print(f"   MFA: Token required but not provided")
            return {"error": "MFA token required for high-risk transaction"}

        mfa_result = require_mfa(token)
        if not mfa_result.get("verified"):
            return {"error": mfa_result.get("error", "MFA verification failed")}

    # Log pending
    log_payout(user_role, amount, receiver_email, "PENDING")

    # Check PayPal credentials
    client_id = os.getenv("PAYPAL_CLIENT_ID")
    client_secret = os.getenv("PAYPAL_CLIENT_SECRET")

    if not client_id or not client_secret:
        print(f"   PayPal: Missing credentials (using mock mode)")
        log_payout(user_role, amount, receiver_email, "MOCK_SUCCESS")

        return {
            "batch_id": f"MOCK_{random.randint(100000, 999999)}",
            "status": "SUCCESS",
            "mode": "mock",
        }

    # Real PayPal execution would go here
    # For now, return mock data
    return {
        "batch_id": f"BATCH_{random.randint(100000, 999999)}",
        "status": "PENDING",
        "mode": "production",
    }


# ===== UTILITY FUNCTIONS =====
def generate_transaction_id() -> str:
    """Generate unique transaction ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_part = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"TXN_{timestamp}_{random_part}"


def sanitize_input(user_input: str) -> str:
    """Sanitize user input to prevent injection"""
    # Remove potentially dangerous characters
    dangerous_patterns = [
        r"<script",
        r"javascript:",
        r"onerror=",
        r"onclick=",
    ]

    sanitized = user_input
    for pattern in dangerous_patterns:
        sanitized = re.sub(pattern, "", sanitized, flags=re.IGNORECASE)

    return sanitized.strip()
