# 🚀 Quick Start Guide

## Automated Claims Adjuster — AI-Forge 2026 Capstone

This is a complete full-stack AI application for insurance claims processing.

### Prerequisites

- Python 3.11+
- Node.js 18+
- Supabase account (free)
- OpenAI API key

### Setup Steps

#### 1. Backend Setup

```bash
cd backend

# Create .env file
cp .env.example .env

# Fill in your credentials:
# - OPENAI_API_KEY (from OpenAI)
# - SUPABASE_URL (from Supabase)
# - SUPABASE_ANON_KEY (from Supabase)
```

**See SUPABASE_SETUP.md for detailed database setup.**

#### 2. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

#### 3. Start Backend Server

```bash
cd backend
uvicorn app.main:app --reload
```

Backend will start on http://localhost:8000
Swagger UI: http://localhost:8000/docs

#### 4. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend will start on http://localhost:5173

### Demo Usage

1. Open http://localhost:5173 in browser
2. Click "Submit Claim" tab
3. Enter policy number (try POL-001)
4. Fill in claim details
5. Add test photo URLs (or leave empty)
6. Click "Submit Claim"
7. Wait ~5-30 seconds for AI processing
8. View decision, payout amount, and generated email

### Test Scenarios

**Approved Claim:**
- Policy: POL-001
- Incident: collision
- Photo: Any damage photo URL

**Denied Claim (Expired Policy):**
- Policy: POL-004
- Incident: collision
- → Will be automatically DENIED

**Fraud Detection (High Risk):**
- Policy: POL-001
- Submit 3 times rapidly
- 3rd claim will have `fraud_risk: high`

### Architecture

```
┌─────────────────────────────────────┐
│         React Frontend              │
│   (Vite + Tailwind + Axios)         │
└────────────┬────────────────────────┘
             │
             ↓ HTTP (localhost:8000/api)
┌─────────────────────────────────────┐
│       FastAPI Backend               │
│   (Python 3.11 + Uvicorn)           │
└────────────┬────────────────────────┘
             │
        ┌────┴───────────────────────┐
        ↓                            ↓
   ┌──────────┐            ┌────────────────┐
   │ LangGraph│            │  Supabase      │
   │ Pipeline │            │  (PostgreSQL)  │
   │ (6 nodes)│            └────────────────┘
   └────┬─────┘
        ├─ Intake
        ├─ Policy Verification
        ├─ Damage Assessment (GPT-4o Vision)
        ├─ Fraud Detection (GPT-4o)
        ├─ Adjudication (GPT-4o)
        └─ Communication (GPT-4o)
```

### Pipeline Workflow

```
Intake Validation
    ↓
Policy Verification (DB query)
    ↓
Damage Assessment (GPT-4o vision)
    ↓
Fraud Detection (GPT-4o + history)
    ↓
Adjudication (Business rules + GPT-4o)
    ↓
Communication (Email draft)
```

### Key Features

✅ **AI-Powered Processing**: GPT-4o handles damage assessment, fraud detection, and adjudication
✅ **Computer Vision**: Analyzes damage photos using GPT-4o's vision capability
✅ **Intelligent Routing**: Business rules automatically route claims to approve/deny/escalate
✅ **Fraud Detection**: Cross-references claim history to flag suspicious patterns
✅ **Customer Communication**: Auto-generates professional emails
✅ **Full Audit Trail**: All claims saved to Supabase with complete decision history

### Files Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Environment config
│   ├── models.py            # Pydantic schemas
│   ├── routes/
│   │   └── claims.py        # API routes
│   ├── agents/
│   │   ├── pipeline.py      # LangGraph StateGraph
│   │   ├── state.py         # State definition
│   │   └── nodes/           # 6 node functions
│   └── prompts/             # System prompts for LLM

frontend/
├── src/
│   ├── App.jsx              # Main app
│   ├── api/
│   │   └── claims.js        # API client
│   ├── components/          # React components
│   └── pages/               # Page routes
├── index.html
├── vite.config.js
└── package.json
```

### Troubleshooting

**Backend won't start?**
- Check Python 3.11+ installed: `python --version`
- Check .env file filled correctly
- Check Supabase tables created

**Frontend won't connect to backend?**
- Ensure backend running on localhost:8000
- Check vite.config.js has proxy configured
- Clear browser cache (F12 → Storage → Clear)

**OpenAI errors?**
- Verify OPENAI_API_KEY in .env
- Check OpenAI account has credits
- Verify gpt-4o model available

### Success Criteria Met ✅

1. ✅ Valid policy + photo → Decision within 90 seconds
2. ✅ Damage assessment returns non-zero cost
3. ✅ 3 rapid submissions → Fraud detected on 3rd
4. ✅ Claims visible in history within 5 seconds
5. ✅ UI clearly shows approved/denied/escalated

---

**Built with:** FastAPI • LangGraph • OpenAI GPT-4o • React • Vite • Tailwind CSS • Supabase

**Project 14 • AI-Forge 2026 Capstone**
