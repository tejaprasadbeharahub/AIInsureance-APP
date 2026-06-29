"""Intake node — validates claim inputs."""
import logging

logger = logging.getLogger(__name__)


def intake_node(state: dict) -> dict:
    """Validate that all required claim fields are present and non-empty.
    
    Returns error if any required field is missing, otherwise returns empty dict.
    """
    required_fields = ["policy_number", "claimant_name", "claimant_email", "incident_type", "incident_description"]
    
    for field in required_fields:
        value = state.get(field, "").strip()
        if not value:
            error_msg = f"Missing required field: {field}"
            logger.error(error_msg)
            return {"error": error_msg}
    
    logger.info(f"Intake validation passed for policy {state.get('policy_number')}")
    return {}
