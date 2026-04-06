from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import time
import requests
from jose import jwt, JWTError
from jose.exceptions import JWTClaimsError, ExpiredSignatureError
import json

app = FastAPI(title="AI PayPal Payout Agent API", version="1.0")

# ===== AUTH0 CONFIGURATION =====
AUTH0_DOMAIN = "dev-0n8uewx213qiqko8.us.auth0.com"
AUTH0_AUDIENCE = "https://auth-agent.joshua"
AUTH0_ISSUER = f"https://{AUTH0_DOMAIN}/"
AUTH0_JWKS_URL = f"https://{AUTH0_DOMAIN}/.well-known/jwks.json"

_jwks_cache = None

# ===== AUDIT LOG =====
audit_logs: List[dict] = []
MAX_LOGS = 100


def add_audit_log(
    user: str,
    action: str,
    amount: str = None,
    receiver: str = None,
    risk: str = None,
    status: str = None,
):
    """Add entry to audit log"""
    entry = {
        "timestamp": datetime.now().isoformat(),
        "user": user,
        "action": action,
        "amount": amount,
        "receiver": receiver,
        "risk": risk,
        "status": status,
    }
    audit_logs.insert(0, entry)
    if len(audit_logs) > MAX_LOGS:
        audit_logs.pop()

    # Also write to file
    try:
        with open("audit.log", "a") as f:
            amount_str = amount or ""
            log_line = f"{entry['timestamp']} | {user} | {action} | {amount_str} | {receiver or ''} | {risk or ''} | {status or ''}\n"
            f.write(log_line)
    except Exception as e:
        print(f"Failed to write audit log: {e}")


def get_jwks():
    """Fetch JWKS from Auth0"""
    global _jwks_cache
    if _jwks_cache is None:
        print(f"Fetching JWKS from {AUTH0_JWKS_URL}")
        response = requests.get(AUTH0_JWKS_URL)
        _jwks_cache = response.json()
    return _jwks_cache


def validate_token(token: str) -> dict:
    """Validate Auth0 JWT token"""
    print(f"\n{'=' * 50}")
    print(f"🔐 JWT VALIDATION")
    print(f"{'=' * 50}")

    try:
        unverified_header = jwt.get_unverified_header(token)
        print(f"   Header: {unverified_header}")

        jwks = get_jwks()

        rsa_key = None
        for key in jwks.get("keys", []):
            if key.get("kid") == unverified_header.get("kid"):
                rsa_key = {
                    "kty": key["kty"],
                    "kid": key["kid"],
                    "use": key["use"],
                    "n": key["n"],
                    "e": key["e"],
                }
                break

        if not rsa_key:
            print("   ❌ No matching key found")
            raise HTTPException(status_code=401, detail="Invalid token: key not found")

        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=["RS256"],
            audience=AUTH0_AUDIENCE,
            issuer=AUTH0_ISSUER,
        )

        print(f"   ✅ Token VALID")
        print(f"   User: {payload.get('email', payload.get('sub'))}")
        print(f"   Scope: {payload.get('scope', '')}")

        return payload

    except ExpiredSignatureError:
        print("   ❌ Token EXPIRED")
        raise HTTPException(status_code=401, detail="Token expired")
    except JWTClaimsError as e:
        print(f"   ❌ Invalid claims: {e}")
        raise HTTPException(status_code=401, detail=f"Invalid claims: {e}")
    except JWTError as e:
        print(f"   ❌ JWT Error: {e}")
        raise HTTPException(status_code=401, detail=f"Invalid token: {e}")


def check_permission(scope: str, required_action: str) -> bool:
    """Check if scope contains required permission"""
    permissions = scope.split() if scope else []
    print(f"   Permissions: {permissions}")
    return required_action in permissions


# ===== MIDDLEWARE =====
@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"\n🔵 REQUEST: {request.method} {request.url.path}")
    start = time.time()
    response = await call_next(request)
    print(
        f"   Status: {response.status_code} | Time: {(time.time() - start) * 1000:.2f}ms"
    )
    return response


# ===== MODELS =====
class PayoutRequest(BaseModel):
    user_input: str
    user_role: str = "admin"
    mfa_token: Optional[str] = None


class PayoutResponse(BaseModel):
    message: str
    risk_level: str
    requires_approval: bool
    status: str


class LogResponse(BaseModel):
    timestamp: str
    user: str
    action: str
    amount: Optional[str]
    receiver: Optional[str]
    risk: Optional[str]
    status: Optional[str]


# ===== ENDPOINTS =====
@app.get("/")
def root():
    return {"name": "AI PayPal Payout Agent", "version": "1.0", "status": "running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/logs", response_model=List[LogResponse])
def get_logs():
    """Get audit logs"""
    print(f"\n📋 Fetching audit logs ({len(audit_logs)} entries)")
    return audit_logs[:10]


@app.post("/payout", response_model=PayoutResponse)
def create_payout(request: PayoutRequest, req: Request):
    """
    Execute payout with JWT validation and RBAC.
    """
    print(f"\n{'=' * 50}")
    print(f"📋 PAYOUT REQUEST")
    print(f"{'=' * 50}")
    print(f"   Input: {request.user_input}")

    # Extract token
    auth_header = req.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        print("   ❌ No authorization header")
        add_audit_log("anonymous", "AUTH_FAILED", status="No token")
        raise HTTPException(status_code=401, detail="Authorization header required")

    token = auth_header.replace("Bearer ", "")
    print(f"   Token: {token[:20]}...")

    # Validate JWT
    try:
        payload = validate_token(token)
    except HTTPException:
        add_audit_log("unknown", "AUTH_FAILED", status="Invalid token")
        raise

    user_email = payload.get("email", payload.get("sub", "unknown"))
    scope = payload.get("scope", "")

    print(f"\n{'=' * 50}")
    print(f"👤 USER: {user_email}")
    print(f"🔑 SCOPE: {scope}")
    print(f"{'=' * 50}")

    # Check RBAC
    if not check_permission(scope, "execute:payout"):
        print("   ❌ Permission DENIED")
        add_audit_log(user_email, "PERMISSION_DENIED", status="Missing scope")
        raise HTTPException(
            status_code=403, detail="Permission denied: 'execute:payout' scope required"
        )

    print("   ✅ Permission GRANTED")

    # Import payout service
    from payout_service import agent_decide_action, classify_risk, require_mfa

    # AI Agent parses input
    print(f"\n{'=' * 50}")
    print(f"🤖 AI AGENT ANALYSIS")
    print(f"{'=' * 50}")
    action = agent_decide_action(request.user_input)

    if "error" in action:
        print(f"   ❌ Parse failed: {action['error']}")
        add_audit_log(user_email, "PARSE_FAILED", status=action["error"])
        raise HTTPException(status_code=400, detail=action["error"])

    print(f"   Action: {action['action']}")
    print(f"   Amount: ${action['amount']}")
    print(f"   Receiver: {action['receiver']}")

    # Risk Classification
    print(f"\n{'=' * 50}")
    print(f"⚠️  RISK ENGINE")
    print(f"{'=' * 50}")
    risk = classify_risk(action["action"], action["amount"])
    print(f"   Level: {risk['risk_level']}")
    print(f"   MFA Required: {risk['requires_mfa']}")
    print(f"   Confirmation Required: {risk.get('requires_confirmation', False)}")

    # Step-up Authentication for HIGH risk
    if risk["requires_mfa"]:
        if not request.mfa_token:
            print("   ⏳ MFA required - returning pending")
            add_audit_log(
                user_email,
                "MFA_REQUIRED",
                amount=action["amount"],
                receiver=action["receiver"],
                risk=risk["risk_level"],
                status="PENDING",
            )
            return PayoutResponse(
                message=f"High-risk transaction (${action['amount']}) requires MFA verification",
                risk_level=risk["risk_level"],
                requires_approval=True,
                status="PENDING_APPROVAL",
            )

        print(f"\n   Verifying MFA token...")
        mfa_result = require_mfa(request.mfa_token)
        if not mfa_result.get("verified"):
            print(f"   ❌ MFA failed: {mfa_result.get('error')}")
            add_audit_log(user_email, "MFA_FAILED", status="Invalid MFA token")
            raise HTTPException(status_code=401, detail="Invalid MFA token")
        print(f"   ✅ MFA verified")

    # Execute payout
    print(f"\n{'=' * 50}")
    print(f"💰 EXECUTING PAYOUT")
    print(f"{'=' * 50}")

    # For demo, return mock response (no real PayPal call)
    if risk["risk_level"] == "LOW":
        add_audit_log(
            user_email,
            "PAYOUT_EXECUTED",
            amount=action["amount"],
            receiver=action["receiver"],
            risk=risk["risk_level"],
            status="SUCCESS",
        )
        return PayoutResponse(
            message=f"You sent ${action['amount']} to {action['receiver']}",
            risk_level=risk["risk_level"],
            requires_approval=False,
            status="SUCCESS",
        )
    else:
        add_audit_log(
            user_email,
            "PAYOUT_APPROVED",
            amount=action["amount"],
            receiver=action["receiver"],
            risk=risk["risk_level"],
            status="COMPLETED",
        )
        return PayoutResponse(
            message=f"You sent ${action['amount']} to {action['receiver']}",
            risk_level=risk["risk_level"],
            requires_approval=True,
            status="COMPLETED",
        )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})
