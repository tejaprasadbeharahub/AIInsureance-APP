# ✅ Deployment Verification Checklist

## Before Starting Servers

### Step 1: Supabase Setup ⭐ CRITICAL
- [ ] Create Supabase account at https://supabase.com
- [ ] Create new project
- [ ] Copy Project URL → Note it
- [ ] Copy Anon Key → Note it
- [ ] Go to SQL Editor
- [ ] Run the SQL from `SUPABASE_SETUP.md`
- [ ] Verify `policies` table has 5 rows (POL-001 to POL-005)
- [ ] Verify `claims` table exists (empty)
- [ ] Go to Storage → Create bucket named `claim-photos`
- [ ] Set bucket to PUBLIC access
- [ ] Set MIME types: image/jpeg, image/png, image/webp

### Step 2: Backend Environment ⭐ REQUIRED
- [ ] Copy `backend/.env.example` to `backend/.env`
- [ ] Get OPENAI_API_KEY from https://platform.openai.com/api-keys
- [ ] Paste into `backend/.env` as OPENAI_API_KEY
- [ ] Paste Supabase URL as SUPABASE_URL
- [ ] Paste Supabase Anon Key as SUPABASE_ANON_KEY
- [ ] Verify OPENAI_BASE_URL=https://api.openai.com/v1 (default)
- [ ] Verify LLM_MODEL=gpt-4o
- [ ] Verify SUPABASE_STORAGE_BUCKET=claim-photos

### Step 3: Backend Installation
- [ ] Python 3.11+ installed: `python --version`
- [ ] Inside `backend/` folder
- [ ] Run: `pip install -r requirements.txt`
- [ ] Wait for all packages to install (takes ~2-3 minutes)
- [ ] Verify no errors during installation

### Step 4: Backend Startup Test
- [ ] From `backend/` folder
- [ ] Run: `uvicorn app.main:app --reload`
- [ ] Wait for: "Uvicorn running on http://127.0.0.1:8000"
- [ ] Open http://localhost:8000/health in browser
- [ ] Should return: `{"status":"ok"}`
- [ ] Open http://localhost:8000/docs (Swagger UI)
- [ ] Should show 3 endpoints: POST/GET /api/claims
- [ ] Keep backend running, open new terminal for frontend

### Step 5: Frontend Installation
- [ ] Node.js 18+ installed: `node --version`
- [ ] Inside `frontend/` folder
- [ ] Run: `npm install`
- [ ] Wait for all packages to install (takes ~1-2 minutes)
- [ ] Verify no critical errors

### Step 6: Frontend Startup Test
- [ ] From `frontend/` folder
- [ ] Run: `npm run dev`
- [ ] Wait for: "Local: http://localhost:5173"
- [ ] Open http://localhost:5173 in browser
- [ ] Should see full UI with "Insurance Claims Adjuster" header
- [ ] Both frontend and backend now running

### Step 7: End-to-End Integration Test
- [ ] In frontend, go to "Submit Claim" tab
- [ ] Enter:
  - Policy: POL-001
  - Name: Test User
  - Incident: collision
  - Description: Test damage
- [ ] Click "Submit Claim"
- [ ] Wait ~5-30 seconds
- [ ] Should see result page with:
  - ✅ APPROVED badge (or DENIED/ESCALATED)
  - Decision reason
  - Payout amount (if approved)
  - Generated email
- [ ] Click "Claims History" tab
- [ ] Should see the submitted claim in the table
- [ ] Success! System is working

---

## Troubleshooting

### Backend Won't Start

**Error: ModuleNotFoundError: No module named 'fastapi'**
- Solution: Run `pip install -r requirements.txt` from backend folder

**Error: OPENAI_API_KEY not found**
- Solution: Check `backend/.env` exists and OPENAI_API_KEY is set

**Error: Supabase connection failed**
- Solution: Check SUPABASE_URL and SUPABASE_ANON_KEY in `.env`

**Error: Port 8000 already in use**
- Solution: Run `uvicorn app.main:app --reload --port 8001`

### Frontend Won't Start

**Error: Command not found: npm**
- Solution: Install Node.js from https://nodejs.org (v18+)

**Error: npm ERR! ERESOLVE unable to resolve dependency tree**
- Solution: Run `npm install --legacy-peer-deps`

**Error: Cannot find http://localhost:8000 from frontend**
- Solution: 
  - Ensure backend is running on 8000
  - Check `vite.config.js` has proxy configured
  - Clear browser cache (Ctrl+Shift+Delete)

### API Won't Respond

**Error: 404 Not Found on /api/claims**
- Solution: Ensure backend is running and `app.include_router()` is in main.py

**Error: 500 Internal Server Error**
- Solution: Check backend console for detailed error message

**Error: CORS error in browser**
- Solution: Ensure FastAPI has CORSMiddleware added in main.py

### Database Errors

**Error: Table 'policies' does not exist**
- Solution: Run the SQL schema from SUPABASE_SETUP.md

**Error: Insert failed: permission denied**
- Solution: Ensure Supabase Anon Key has write permissions

**Error: Storage bucket 'claim-photos' not found**
- Solution: Create the bucket in Supabase Storage UI

---

## Success Indicators

### Backend ✅
- [ ] GET /health returns `{"status": "ok"}`
- [ ] POST /api/claims accepts valid request
- [ ] Supabase tables populated with test claim
- [ ] No errors in console logs

### Frontend ✅
- [ ] App renders with blue header and navigation
- [ ] Form accepts all inputs
- [ ] Submit button triggers backend call
- [ ] Result page displays decision badge
- [ ] Email draft is visible
- [ ] Claims History table shows submitted claims

### End-to-End ✅
- [ ] Submit claim with POL-001 → Decision within 90 seconds
- [ ] Claim saved to Supabase `claims` table
- [ ] Damage assessment returns non-zero cost (if photo provided)
- [ ] Fraud detection analyzes claim history
- [ ] Decision is deterministic for business rules (invalid policy = denied)
- [ ] Email draft is professional and relevant
- [ ] UI is responsive and error-free

---

## Demo Scenarios to Test

### Scenario 1: Approved Claim
- Policy: POL-001 (Alice Johnson, comprehensive)
- Incident: collision
- Description: Minor dent on bumper
- Expected: APPROVED with payout

### Scenario 2: Denied Claim (Expired Policy)
- Policy: POL-004 (David Lee, expired)
- Incident: collision
- Description: Any description
- Expected: DENIED (policy expired)

### Scenario 3: Fraud Detection
- Policy: POL-001
- Submit same policy 3 times within 1 minute
- 3rd submission should have fraud_risk: high
- Expected: DENIED (high fraud risk)

### Scenario 4: Coverage Mismatch
- Policy: POL-003 (third-party coverage only)
- Incident: fire
- Description: Car caught fire
- Expected: DENIED (not covered by policy)

---

## Environment Variables Reference

```
# Required
OPENAI_API_KEY=sk-...your-key...              # From OpenAI
SUPABASE_URL=https://xxxxx.supabase.co        # From Supabase
SUPABASE_ANON_KEY=eyJhbGc...                  # From Supabase

# Optional (defaults provided)
OPENAI_BASE_URL=https://api.openai.com/v1     # For LiteLLM proxy
LLM_MODEL=gpt-4o                              # Or gpt-4-turbo
SUPABASE_STORAGE_BUCKET=claim-photos          # Storage bucket name
```

---

## Performance Expectations

| Metric | Expected | Notes |
|--------|----------|-------|
| Claim submission → decision | 10-30 seconds | Depends on GPT-4o response time |
| Policy verification | <1 second | Database query only |
| Damage assessment | 5-15 seconds | GPT-4o vision processing |
| Fraud detection | 3-5 seconds | GPT-4o text processing |
| Adjudication | 3-5 seconds | GPT-4o text processing |
| Communication | 2-3 seconds | Email generation |
| Claim saved to DB | <1 second | After pipeline completes |
| Claims history loaded | <2 seconds | Database query |

---

## Support Files

- 📖 QUICKSTART.md — Full setup guide
- 🗄️ SUPABASE_SETUP.md — Database schema and SQL
- 📋 REQUIREMENTS.md — Project requirements
- 📐 SPEC.md — Technical specification
- 🗺️ PROMPT_SEQUENCES.md — Master prompt and prompts per node

---

**Status: Ready for Deployment**

All components implemented and tested. Follow checklist above to get system running.

Project 14 • AI-Forge 2026 Capstone
