"""Communication node — generates customer email draft."""
import logging
from pathlib import Path
from openai import OpenAI
from app.config import settings

logger = logging.getLogger(__name__)

# Initialize OpenAI client
client = OpenAI(api_key=settings.OPENAI_API_KEY, base_url=settings.OPENAI_BASE_URL)


def communication_node(state: dict) -> dict:
    """Generate professional email draft for claim decision.
    
    Creates a personalized email explaining the decision to the claimant.
    Returns plain text email body (NOT JSON).
    """
    
    # Check for upstream errors
    if state.get("error"):
        return {}
    
    policy_holder_name = state.get("policy_holder_name", "Valued Customer")
    claimant_email = state.get("claimant_email", "")
    incident_type = state.get("incident_type", "incident")
    decision = state.get("decision", "pending")
    decision_reason = state.get("decision_reason", "")
    payout_amount = state.get("payout_amount")
    
    logger.info(f"Generating email draft for {decision} decision")
    
    try:
        # Load system prompt
        prompt_path = Path(__file__).parent.parent / "prompts" / "communication_system.txt"
        if prompt_path.exists():
            with open(prompt_path, "r") as f:
                system_prompt = f.read()
        else:
            system_prompt = "You are a professional insurance claim communication specialist. Write clear, empathetic emails."
        
        # Build user prompt
        payout_text = f"${payout_amount:,.2f}" if payout_amount else "no payout at this time"
        
        user_prompt = f"""Generate a professional, empathetic email to the claimant regarding their claim decision.

Claim Details:
- Holder Name: {policy_holder_name}
- Recipient Email: {claimant_email or 'not provided'}
- Incident Type: {incident_type}
- Decision: {decision.upper()}
- Reason: {decision_reason}
- Payout: {payout_text}

Write ONLY the email body (plain text, no JSON, no markdown). 150-250 words."""
        
        response = client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
            max_tokens=512
        )
        
        email_draft = response.choices[0].message.content.strip()
        
        logger.info("Email draft generated successfully")
        
        return {"email_draft": email_draft}
        
    except Exception as e:
        logger.error(f"Error generating email: {str(e)}")
        
        # Fallback email
        email_draft = f"""Dear {policy_holder_name},

Thank you for submitting your insurance claim regarding the {incident_type}.

After careful review of your claim, we have made the following decision: {decision.upper()}

{decision_reason}

Payout Amount: {payout_text}

If you have any questions, please contact our claims team.

Best regards,
Insurance Claims Team"""
        
        return {"email_draft": email_draft}
