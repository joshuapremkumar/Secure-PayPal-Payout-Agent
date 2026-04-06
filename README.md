# 🚀 Secure PayPal Payout Agent

### AI-Powered, Risk-Aware, Auth0-Secured Financial Agent

---

## 🧠 Overview

**Secure PayPal Payout Agent** is a full-stack AI-driven system that enables users to execute financial payouts using natural language — while enforcing strict authorization, risk controls, and auditability.

This project demonstrates how **AI agents can operate safely within real-world financial systems** using:

* 🔐 Auth0 Token-based Authorization
* 🎯 Role-Based Access Control (RBAC)
* ⚠️ Risk-Aware Decision Engine
* 🔑 Step-up Authentication (MFA simulation)
* 📊 Audit Logging & Observability

---

## 🎯 Problem Statement

Modern payment SDKs like the PayPal Payouts Python SDK provide powerful capabilities to execute payouts programmatically. However, they primarily focus on **execution**, not **secure, user-aware authorization**.

This creates critical gaps when integrating with AI agents or automated systems:

* No built-in **user-level permission boundaries**
* No **risk-based execution controls**
* No **step-up authentication for high-stakes actions**
* Limited visibility into **who authorized what and why**

As AI agents become capable of performing real-world financial actions, these gaps introduce serious risks:

* Unauthorized transactions
* Lack of user control
* Poor auditability

---

## 💡 Our Solution

The Secure PayPal Payout Agent extends traditional payout capabilities by introducing a **secure execution layer powered by Auth0**.

It transforms simple API-based payouts into a **permission-aware, risk-sensitive, and auditable AI agent system**, where:

* Every action is **authorized via scoped tokens**
* High-risk operations require **step-up authentication**
* Users retain **full visibility and control**
* All actions are **logged and traceable**

---

> Instead of asking *"Can this API execute a payout?"*
> We ask:
> **"Should this agent be allowed to execute this action right now?"**

---

## 💡 Key Features

### 🤖 AI Agent Layer

- Interprets natural language commands
  - *Example:* `Send $100 to john@gmail.com`
- Extracts:
  - Amount
  - Recipient
- Simulates reasoning for transparency

---

### 🔐 Security Model (Core Highlight)

- Auth0-based authentication
- JWT token validation (backend)
- Scope-based authorization (`execute:payout`)
- **Token Vault Pattern**: No token storage (in-memory only)

✅ Prevents unauthorized execution
✅ Enforces explicit permission boundaries

---

### ⚠️ Risk Engine

| Amount   | Risk Level | Action           |
| -------- | ---------- | ---------------- |
| < $50    | LOW        | Execute directly |
| $50–$100 | MEDIUM     | Monitor          |
| > $100   | HIGH       | Require approval  |

---

### 🔑 Step-Up Authentication

For high-risk payouts (> $100):

- Requires additional verification (MFA simulation)
- Prevents blind execution

---

### 📊 Audit Logging

Every action is recorded:

```
TIMESTAMP | USER | ACTION | AMOUNT | RECEIVER | RISK | STATUS
```

✅ Transparency
✅ Traceability
✅ Debugging

---

### 🖥️ Frontend Dashboard

- User profile display
- Permission visibility
- Natural language input
- Risk indicator
- Execution result panel
- Audit log viewer

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend                              │
│                  (Auth0 SPA + Dashboard)                     │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     Auth0 Cloud                              │
│              (Authentication + JWT Issuance)                 │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │  AI Agent    │  │ Risk Engine  │  │ Auth Module  │    │
│  │  (Parser)    │  │ (Classifier) │  │ (JWT Valid)  │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │   MFA Auth   │  │   Payout     │  │ Audit Logger │    │
│  │   (Step-up)  │  │   Service    │  │              │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 Execution Flow

1. User logs in via **Auth0**
2. JWT token issued with `execute:payout` scope
3. User enters payout command (e.g., "Send $50 to john@email.com")
4. **AI Agent** parses intent and extracts parameters
5. **Risk Engine** evaluates action
6. If HIGH risk → **Step-up authentication** required
7. **Backend** validates token + scope
8. Action executed or blocked
9. All actions **Logged for audit**

---

## 🧪 Example

**Input:**

```
Send $120 to test@email.com
```

**System Behavior:**

| Step    | Result                      |
|---------|----------------------------|
| Intent  | Detected: payout           |
| Amount  | $120                       |
| Risk    | HIGH (> $100)              |
| MFA     | Required                   |
| Final   | PENDING_APPROVAL           |

---

## 🔐 Auth0 Configuration

**Application Settings:**
- Domain: `dev-0n8uewx213qiqko8.us.auth0.com`
- Client ID: `72QdUvn3C11H6ja7wyyKcMyDk3wxHT6P`
- Audience: `https://auth-agent.joshua`

**Required Scopes:**
```
openid profile email execute:payout
```

**Allowed URLs:**
- Callback: `http://localhost:5173`
- Logout: `http://localhost:5173`

---

## ⚙️ Setup Instructions

### Prerequisites

- Node.js 18+
- Python 3.10+
- npm or yarn
- Auth0 account

### 🔹 Backend

```bash
# Navigate to project
cd Payouts-Python-SDK

# Install dependencies
pip install fastapi uvicorn python-jose requests pydantic

# Run server
python -m uvicorn main:app --reload --port 8000
```

### 🔹 Frontend

```bash
# Navigate to frontend
cd Payouts-Python-SDK/frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

### 🔹 Environment Variables (Optional)

```bash
export PAYPAL_CLIENT_ID=your_paypal_client_id
export PAYPAL_CLIENT_SECRET=your_paypal_client_secret
```

---

## 📡 API Endpoints

### POST `/payout`

Execute payout action with JWT validation.

**Headers:**
```
Authorization: Bearer <jwt_token>
```

**Body:**
```json
{
  "user_input": "Send $50 to john@email.com",
  "user_role": "admin"
}
```

**Response:**
```json
{
  "message": "You sent $50 to john@email.com",
  "risk_level": "LOW",
  "requires_approval": false,
  "status": "SUCCESS"
}
```

### GET `/logs`

Fetch recent audit logs.

**Response:**
```json
[
  {
    "timestamp": "2024-01-15T10:30:00",
    "user": "user@email.com",
    "action": "PAYOUT_EXECUTED",
    "amount": "50",
    "receiver": "john@email.com",
    "risk": "LOW",
    "status": "SUCCESS"
  }
]
```

### GET `/health`

Health check endpoint.

---

## 🧠 Why This Matters

This project demonstrates:

- How **AI agents can operate safely** with proper controls
- How **permissions must govern automation**
- How **financial systems require layered security**
- The **Token Vault pattern** for secure token handling
- **RBAC enforcement** at the API level

---

## 🚀 Future Improvements

- [ ] Real PayPal SDK integration
- [ ] Real MFA (OTP / Authenticator / Biometrics)
- [ ] Policy-based access control (ABAC)
- [ ] Multi-agent orchestration
- [ ] Dashboard analytics
- [ ] Transaction signing with hardware wallets
- [ ] Rate limiting and abuse prevention

---

## 📁 Project Structure

```
Payouts-Python-SDK/
├── frontend/
│   └── index.html          # Single-page dashboard UI
├── main.py                  # FastAPI backend with JWT validation
├── payout_service.py        # AI Agent, Risk Engine, MFA
├── audit.log               # Audit trail (generated)
├── payout.log              # Payout logs (generated)
└── README.md               # This file
```

---

## 🔒 Security Best Practices Implemented

1. **Token Vault Pattern** - Tokens stored in memory only, never localStorage
2. **JWT Verification** - Full signature validation using Auth0 JWKS
3. **RBAC Enforcement** - Scope checked before any action
4. **Risk-Based Controls** - Automatic escalation for high-value transactions
5. **Audit Logging** - Complete trail of all actions
6. **Input Sanitization** - User input cleaned before processing

---

## 👨‍💻 Author

**Joshua Premkumar**
AI + Security + Systems

---

## ⭐ Final Thought

> AI agents shouldn't just be powerful —
> they should be **accountable, secure, and controllable**.

---

⭐ If you found this useful, give it a star!
