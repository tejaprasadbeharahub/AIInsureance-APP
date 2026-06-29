"""Adjudication node — makes final claim decision."""
import logging
import json
from pathlib import Path
from openai import OpenAI
from app.config import settings

logger = logging.getLogger(__name__)

# Initialize OpenAI client
client = OpenAI(api_key=settings.OPENAI_API_KEY, base_url=settings.OPENAI_BASE_URL)


def adjudication_node(state: dict) -> dict:
    """Apply business rules and LLM reasoning to make final decision.
    
    Business Rules (applied in order, no LLM needed):
    1. policy_valid == False → denied
    2. fraud_risk == 'high' → denied
    3. fraud_risk == 'medium' → escalated
    4. estimated_repair_cost > coverage_limit → escalated
    
    Otherwise: call GPT-4o for final reasoning.
    """
    
    # Check for upstream errors
    if state.get("error"):
        return {}
    
    policy_valid = state.get("policy_valid")
    fraud_risk = state.get("fraud_risk")
    fraud_flags = state.get("fraud_flags", [])
    estimated_repair_cost = state.get("estimated_repair_cost", 0)
    coverage_limit = state.get("coverage_limit", 0)
    deductible = state.get("deductible", 0)
    
    logger.info("Starting adjudication decision process")
    
    # Rule 1: policy_valid == False → denied
    if policy_valid is False:
        logger.info("Rule 1: Policy invalid → DENIED")
        return {
            "decision": "denied",
            "decision_reason": "Policy is invalid, inactive, or does not cover this incident type.",
            "payout_amount": None
        }
    
    # Rule 2: fraud_risk == "high" → denied
    if fraud_risk == "high":
        flags_text = ", ".join(fraud_flags) if fraud_flags else "high risk detected"
        logger.info(f"Rule 2: High fraud risk → DENIED")
        return {
            "decision": "denied",
            "decision_reason": f"High fraud risk detected. Flags: {flags_text}",
            "payout_amount": None
        }
    
    # Rule 3: fraud_risk == "medium" → escalated
    if fraud_risk == "medium":
        logger.info("Rule 3: Medium fraud risk → ESCALATED")
        return {
            "decision": "escalated",
            "decision_reason": "Medium fraud risk — requires human adjuster review.",
            "payout_amount": None
        }
    
    # Rule 4: estimated_repair_cost > coverage_limit → escalated
    if estimated_repair_cost > coverage_limit:
        logger.info(f"Rule 4: Cost ${estimated_repair_cost} > limit ${coverage_limit} → ESCALATED")
        return {
            "decision": "escalated",
            "decision_reason": f"Claim amount (${estimated_repair_cost:,.0f}) exceeds coverage limit (${coverage_limit:,.0f}).",
            "payout_amount": None
        }
    
    # All rules passed → call GPT-4o for final adjudication
    logger.info("All business rules passed → calling GPT-4o for final adjudication")
    
    try:
        # Load system prompt
        prompt_path = Path(__file__).parent.parent / "prompts" / "adjudication_system.txt"
        if prompt_path.exists():
            with open(prompt_path, "r") as f:
                system_prompt = f.read()
        else:
            system_prompt = "You are an insurance claims adjudicator. Make fair, impartial decisions based on the evidence."
        
        # Build context for GPT-4o
        context = f"""Claim Details:
- Incident: {state.get('incident_type')}
- Description: {state.get('incident_description')}
- Damage: {state.get('damage_description')}
- Estimated Cost: ${estimated_repair_cost:,.2f}
- Coverage Limit: ${coverage_limit:,.2f}
- Deductible: ${deductible:,.2f}
- Policy Valid: {policy_valid}
- Fraud Risk: {fraud_risk}

All business rules passed. Decide whether to APPROVE or ESCALATE this claim.

Respond with ONLY valid JSON:
{{"decision": "approved" or "escalated", "decision_reason": "brief explanation"}}"""
        
        response = client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": context}
            ],
            temperature=0.1,
            max_tokens=1024
        )
        
        response_text = response.choices[0].message.content.strip()
        
        # Strip markdown fences
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        if response_text.endswith("```"):
            response_text = response_text.rsplit("```", 1)[0]
        
        # Parse decision
        decision_data = json.loads(response_text)
        decision = decision_data.get("decision", "escalated").lower()
        
        # Calculate payout if approved
        payout_amount = None
        if decision == "approved":
            payout_amount = max(0.0, estimated_repair_cost - deductible)
        
        logger.info(f"Adjudication complete: decision={decision}, payout=${payout_amount}")
        
        return {
            "decision": decision,
            "decision_reason": decision_data.get("decision_reason", "Adjudication complete"),
            "payout_amount": payout_amount
        }
        
    except Exception as e:
        logger.error(f"Error in adjudication: {str(e)}")
        return {
            "decision": "escalated",
            "decision_reason": "Claim requires human review due to processing error",
            "payout_amount": None
        }
