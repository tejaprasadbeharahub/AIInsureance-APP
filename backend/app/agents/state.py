"""LangGraph state definition for claims processing pipeline."""
from typing import TypedDict, Optional, List


class ClaimsState(TypedDict):
    """State object for claims adjudication pipeline.
    
    Contains input data, outputs from each node, and error handling.
    """
    
    # ===== INPUTS (from claim submission) =====
    policy_number: str
    claimant_name: str
    claimant_email: str
    incident_type: str
    incident_description: str
    photo_urls: List[str]
    
    # ===== POLICY VERIFICATION OUTPUTS =====
    policy_valid: Optional[bool]
    policy_holder_name: Optional[str]
    coverage_type: Optional[str]
    coverage_limit: Optional[float]
    deductible: Optional[float]
    
    # ===== DAMAGE ASSESSMENT OUTPUTS =====
    damage_description: Optional[str]
    estimated_repair_cost: Optional[float]
    damage_severity: Optional[str]  # 'low' | 'medium' | 'high'
    
    # ===== FRAUD DETECTION OUTPUTS =====
    fraud_risk: Optional[str]  # 'low' | 'medium' | 'high'
    fraud_flags: Optional[List[str]]
    
    # ===== ADJUDICATION OUTPUTS =====
    decision: Optional[str]  # 'approved' | 'denied' | 'escalated'
    decision_reason: Optional[str]
    payout_amount: Optional[float]
    
    # ===== COMMUNICATION OUTPUT =====
    email_draft: Optional[str]
    
    # ===== ERROR HANDLING =====
    error: Optional[str]
