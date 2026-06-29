"""Pydantic models for API requests and responses."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ClaimSubmissionRequest(BaseModel):
    """Request model for submitting a new claim."""
    policy_number: str = Field(..., min_length=1, description="Insurance policy number")
    claimant_name: str = Field(..., min_length=1, description="Name of claim submitter")
    claimant_email: str = Field(..., min_length=5, description="Email address for claim updates")
    incident_type: str = Field(..., min_length=1, description="Type of incident (collision, theft, fire, etc)")
    incident_description: str = Field(..., min_length=1, description="Description of what happened")
    photo_urls: List[str] = Field(default_factory=list, description="List of photo URLs for damage assessment")


class ClaimResultResponse(BaseModel):
    """Response model for claim decision."""
    claim_id: Optional[str] = None
    policy_number: str
    claimant_name: str
    claimant_email: str
    incident_type: str
    
    # Policy verification
    policy_valid: Optional[bool] = None
    policy_holder_name: Optional[str] = None
    coverage_type: Optional[str] = None
    coverage_limit: Optional[float] = None
    deductible: Optional[float] = None
    
    # Damage assessment
    damage_description: Optional[str] = None
    estimated_repair_cost: Optional[float] = None
    damage_severity: Optional[str] = None
    
    # Fraud detection
    fraud_risk: Optional[str] = None
    fraud_flags: Optional[List[str]] = None
    
    # Adjudication
    decision: Optional[str] = None
    decision_reason: Optional[str] = None
    payout_amount: Optional[float] = None
    
    # Communication
    email_draft: Optional[str] = None
    email_sent: Optional[bool] = None
    
    # Metadata
    created_at: Optional[datetime] = None
    error: Optional[str] = None


class ClaimsHistoryResponse(BaseModel):
    """Response model for claims history."""
    claims: List[ClaimResultResponse]
    total_count: int
