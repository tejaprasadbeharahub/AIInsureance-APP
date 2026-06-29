"""Policy verification node — checks policy validity and coverage."""
import logging
from supabase import create_client
from datetime import date
from app.config import settings

logger = logging.getLogger(__name__)

# Initialize Supabase client
supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)


def policy_verification_node(state: dict) -> dict:
    """Query Supabase for policy and verify it's active and covers the incident.
    
    Business Logic:
    - Policy must exist
    - is_active must be True
    - expiry_date must be >= today
    - incident_type must be covered by coverage_type
    
    Coverage Mapping:
    - collision → [comprehensive, collision, third-party]
    - theft → [comprehensive, theft]
    - fire → [comprehensive, fire]
    - weather → [comprehensive]
    - vandalism → [comprehensive]
    """
    
    # Check for upstream errors
    if state.get("error"):
        return {}
    
    policy_number = state.get("policy_number")
    incident_type = state.get("incident_type", "").lower()
    
    logger.info(f"Verifying policy {policy_number} for incident type {incident_type}")
    
    # Coverage mapping
    coverage_map = {
        "collision": ["comprehensive", "collision", "third-party"],
        "theft": ["comprehensive", "theft"],
        "fire": ["comprehensive", "fire"],
        "weather": ["comprehensive"],
        "vandalism": ["comprehensive"],
    }
    
    allowed_coverage = coverage_map.get(incident_type, [])
    
    try:
        # Query policies table
        response = supabase.table("policies").select("*").eq("policy_number", policy_number).execute()
        
        if not response.data or len(response.data) == 0:
            logger.warning(f"Policy {policy_number} not found in database")
            return {"policy_valid": False}
        
        policy = response.data[0]
        
        # Check if policy is active
        if not policy.get("is_active"):
            logger.warning(f"Policy {policy_number} is inactive")
            return {"policy_valid": False}
        
        # Check expiry date
        expiry_date = policy.get("expiry_date")
        if expiry_date and isinstance(expiry_date, str):
            expiry_date = date.fromisoformat(expiry_date)
        
        if expiry_date and expiry_date < date.today():
            logger.warning(f"Policy {policy_number} expired on {expiry_date}")
            return {"policy_valid": False}
        
        # Check coverage type
        coverage_type = policy.get("coverage_type", "").lower()
        if coverage_type not in allowed_coverage:
            logger.warning(f"Policy {policy_number} coverage '{coverage_type}' does not cover '{incident_type}'")
            return {"policy_valid": False}
        
        # All checks passed
        logger.info(f"Policy {policy_number} verified successfully")
        return {
            "policy_valid": True,
            "policy_holder_name": policy.get("holder_name"),
            "coverage_type": policy.get("coverage_type"),
            "coverage_limit": float(policy.get("coverage_limit", 0)),
            "deductible": float(policy.get("deductible", 0)),
        }
        
    except Exception as e:
        logger.error(f"Error verifying policy {policy_number}: {str(e)}")
        return {"policy_valid": False}
