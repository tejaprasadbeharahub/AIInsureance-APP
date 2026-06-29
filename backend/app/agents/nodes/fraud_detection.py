"""Fraud detection node — analyzes claim for fraudulent signals."""
import logging
import json
from pathlib import Path
from datetime import datetime, timedelta
from openai import OpenAI
from supabase import create_client
from app.config import settings

logger = logging.getLogger(__name__)

# Initialize clients
client = OpenAI(api_key=settings.OPENAI_API_KEY, base_url=settings.OPENAI_BASE_URL)
supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)


def fraud_detection_node(state: dict) -> dict:
    """Analyze claim for fraud signals by cross-referencing with historical data.
    
    Queries prior claims for the same policy and uses GPT-4o to identify
    potential fraud patterns and red flags.
    """
    
    # Check for upstream errors
    if state.get("error"):
        return {}
    
    policy_number = state.get("policy_number")
    claimant_name = state.get("claimant_name")
    incident_type = state.get("incident_type")
    incident_description = state.get("incident_description")
    
    logger.info(f"Starting fraud detection for policy {policy_number}")
    
    try:
        # Query prior claims history (last 30 days)
        thirty_days_ago = (datetime.utcnow() - timedelta(days=30)).isoformat()

        try:
            response = supabase.table("claims")\
                .select("*")\
                .eq("policy_number", policy_number)\
                .gte("created_at", thirty_days_ago)\
                .order("created_at", desc=True)\
                .limit(10)\
                .execute()
            prior_claims = response.data if response.data else []
        except Exception as claims_error:
            if "PGRST205" in str(claims_error) and "public.claims" in str(claims_error):
                logger.warning("Claims table not found; continuing fraud detection without prior history")
                prior_claims = []
            else:
                raise

        logger.info(f"Found {len(prior_claims)} prior claims for policy {policy_number}")
        
        # Load system prompt
        prompt_path = Path(__file__).parent.parent / "prompts" / "fraud_detection_system.txt"
        if prompt_path.exists():
            with open(prompt_path, "r") as f:
                system_prompt = f.read()
        else:
            system_prompt = "You are a fraud detection specialist. Analyze the claim and history for fraud signals."
        
        # Format prior claims for analysis
        prior_claims_text = json.dumps(prior_claims, indent=2, default=str) if prior_claims else "No prior claims"
        
        # Build user prompt
        user_prompt = f"""Analyze this insurance claim for fraud signals:

Current Claim:
- Policy Number: {policy_number}
- Claimant: {claimant_name}
- Incident Type: {incident_type}
- Description: {incident_description}

Prior Claims History (30 days):
{prior_claims_text}

Respond with ONLY valid JSON containing:
- fraud_risk: 'low', 'medium', or 'high'
- fraud_flags: list of specific red flags detected (or empty list)

Example: {{"fraud_risk": "medium", "fraud_flags": ["repeated claims", "similar incidents"]}}"""
        
        # Call OpenAI
        response = client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2,
            max_tokens=512
        )
        
        response_text = response.choices[0].message.content.strip()
        
        # Strip markdown fences if present
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        if response_text.endswith("```"):
            response_text = response_text.rsplit("```", 1)[0]
        
        # Parse JSON
        fraud_data = json.loads(response_text)
        
        fraud_risk = fraud_data.get("fraud_risk", "low").lower()
        fraud_flags = fraud_data.get("fraud_flags", [])
        
        logger.info(f"Fraud detection complete: risk={fraud_risk}, flags={len(fraud_flags)}")
        
        return {
            "fraud_risk": fraud_risk,
            "fraud_flags": fraud_flags if isinstance(fraud_flags, list) else []
        }
        
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse fraud detection JSON: {str(e)}")
        return {"fraud_risk": "medium", "fraud_flags": ["parse_error"]}
    except Exception as e:
        logger.error(f"Error in fraud detection: {str(e)}")
        return {"fraud_risk": "medium", "fraud_flags": ["detection_error"]}
