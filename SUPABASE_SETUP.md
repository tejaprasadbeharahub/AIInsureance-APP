# Supabase Setup Instructions for Claims Adjuster

## Step 1: Create Supabase Project

1. Go to https://supabase.com and create a free account
2. Create a new project
3. Copy your **Project URL** and **Anon Key** from Project Settings → API

## Step 2: Run SQL Schema

In your Supabase Dashboard, go to **SQL Editor** and run the following SQL:

```sql
-- 2.1 policies table (seeded with mock data)
CREATE TABLE IF NOT EXISTS policies (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  policy_number   TEXT UNIQUE NOT NULL,
  holder_name     TEXT NOT NULL,
  coverage_type   TEXT NOT NULL,     -- 'comprehensive' | 'collision' | 'third-party' | 'fire' | 'theft'
  coverage_limit  DECIMAL NOT NULL,
  deductible      DECIMAL NOT NULL,
  is_active       BOOLEAN DEFAULT true,
  expiry_date     DATE NOT NULL
);

-- Seed data
INSERT INTO policies (policy_number, holder_name, coverage_type, coverage_limit, deductible, is_active, expiry_date)
VALUES
  ('POL-001', 'Alice Johnson',   'comprehensive', 50000.00, 500.00,  true,  '2026-12-31'),
  ('POL-002', 'Bob Martinez',    'collision',     30000.00, 1000.00, true,  '2026-06-30'),
  ('POL-003', 'Carol Williams',  'third-party',   15000.00, 250.00,  true,  '2026-09-30'),
  ('POL-004', 'David Lee',       'comprehensive', 75000.00, 750.00,  false, '2024-12-31'),
  ('POL-005', 'Emily Chen',      'fire',          40000.00, 500.00,  true,  '2026-12-31');

-- 2.2 claims table
CREATE TABLE IF NOT EXISTS claims (
  id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  policy_number           TEXT NOT NULL,
  claimant_name           TEXT NOT NULL,
  incident_type           TEXT NOT NULL,
  incident_description    TEXT NOT NULL,
  photo_urls              JSONB DEFAULT '[]',
  -- policy verification outputs
  policy_valid            BOOLEAN,
  policy_holder_name      TEXT,
  coverage_type           TEXT,
  coverage_limit          DECIMAL,
  deductible              DECIMAL,
  -- damage assessment outputs
  damage_description      TEXT,
  estimated_repair_cost   DECIMAL,
  damage_severity         TEXT,  -- 'low' | 'medium' | 'high'
  -- fraud detection outputs
  fraud_risk              TEXT,  -- 'low' | 'medium' | 'high'
  fraud_flags             JSONB DEFAULT '[]',
  -- adjudication outputs
  decision                TEXT CHECK (decision IN ('approved', 'denied', 'escalated')),
  decision_reason         TEXT,
  payout_amount           DECIMAL,
  -- communication output
  email_draft             TEXT,
  -- metadata
  created_at              TIMESTAMPTZ DEFAULT now()
);

-- Create index for faster queries
CREATE INDEX idx_claims_policy_number ON claims(policy_number);
CREATE INDEX idx_claims_created_at ON claims(created_at DESC);
```

## Step 3: Create Storage Bucket

1. Go to **Storage** → **Create Bucket**
2. Name: `claim-photos`
3. Check **Public** (allow public access for GPT-4o vision)
4. Allowed MIME types: `image/jpeg, image/png, image/webp`
5. Create

## Step 4: Update Backend Environment

1. Copy `backend/.env.example` to `backend/.env`
2. Fill in your Supabase credentials:
   - `SUPABASE_URL`: Your project URL from Step 1
   - `SUPABASE_ANON_KEY`: Your anon key from Step 1
   - `OPENAI_API_KEY`: Your OpenAI API key

## Step 5: Verify Setup

- Tables exist: `policies` and `claims`
- Storage bucket exists: `claim-photos`
- Environment variables are set in `backend/.env`
- All dependencies installed: `pip install -r backend/requirements.txt`

---

**That's it!** Your backend is ready to connect to Supabase. Proceed with starting the servers.
