"""Claims adjudication routes."""
import logging
import re
import uuid
import smtplib
from datetime import datetime
from email.message import EmailMessage
from fastapi import APIRouter, HTTPException, Request, UploadFile
from pydantic import ValidationError
from supabase import create_client
from app.models import ClaimSubmissionRequest, ClaimResultResponse, ClaimsHistoryResponse
from app.config import settings
from app.agents.pipeline import pipeline

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/claims", tags=["claims"])

# Fallback runtime cache used when Supabase claims table is unavailable.
LOCAL_CLAIMS_CACHE: list[dict] = []

# Initialize Supabase client
supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)

ALLOWED_IMAGE_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}


def _is_missing_claims_table_error(error: Exception) -> bool:
    """Return True when Supabase reports missing public.claims table."""
    error_text = str(error)
    return "PGRST205" in error_text and "public.claims" in error_text


def _build_claim_response(claim: dict) -> ClaimResultResponse:
    """Map a claims record dictionary to API response model."""
    return ClaimResultResponse(
        claim_id=claim.get("id") or claim.get("claim_id"),
        policy_number=claim.get("policy_number"),
        claimant_name=claim.get("claimant_name"),
        claimant_email=claim.get("claimant_email", ""),
        incident_type=claim.get("incident_type"),
        policy_valid=claim.get("policy_valid"),
        policy_holder_name=claim.get("policy_holder_name"),
        coverage_type=claim.get("coverage_type"),
        coverage_limit=claim.get("coverage_limit"),
        deductible=claim.get("deductible"),
        damage_description=claim.get("damage_description"),
        estimated_repair_cost=claim.get("estimated_repair_cost"),
        damage_severity=claim.get("damage_severity"),
        fraud_risk=claim.get("fraud_risk"),
        fraud_flags=claim.get("fraud_flags"),
        decision=claim.get("decision"),
        decision_reason=claim.get("decision_reason"),
        payout_amount=claim.get("payout_amount"),
        email_draft=claim.get("email_draft"),
        email_sent=claim.get("email_sent"),
        created_at=claim.get("created_at"),
        error=claim.get("error"),
    )


def _send_claim_email(recipient_email: str, subject: str, body: str) -> bool:
    """Send claim decision email using SMTP only."""
    if not recipient_email or not body:
        return False

    if not settings.SMTP_HOST or not settings.SMTP_FROM_EMAIL:
        logger.info("SMTP not configured; skipping outbound claim email")
        return False

    try:
        message = EmailMessage()
        message["From"] = settings.SMTP_FROM_EMAIL
        message["To"] = recipient_email
        message["Subject"] = subject
        message.set_content(body)

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as smtp:
            if settings.SMTP_USE_TLS:
                smtp.starttls()
            if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
                smtp.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            smtp.send_message(message)
        return True
    except Exception as smtp_error:
        logger.error(f"Failed to send claim email to {recipient_email}: {smtp_error}")
        return False


def _safe_filename(filename: str) -> str:
    """Return a filesystem-safe filename for object storage paths."""
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", filename or "upload")
    return cleaned[:120]


async def _upload_claim_photos(claim_id: str, photo_files: list[UploadFile]) -> list[str]:
    """Upload claim photos to Supabase Storage and return public URLs."""
    uploaded_urls: list[str] = []

    for photo in photo_files:
        if not photo.filename:
            continue

        content_type = (photo.content_type or "").lower()
        if content_type and content_type not in ALLOWED_IMAGE_CONTENT_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type '{content_type}' for {photo.filename}",
            )

        file_bytes = await photo.read()
        if not file_bytes:
            continue

        object_name = f"{claim_id}/{uuid.uuid4()}_{_safe_filename(photo.filename)}"

        try:
            supabase.storage.from_(settings.SUPABASE_STORAGE_BUCKET).upload(
                path=object_name,
                file=file_bytes,
                file_options={"content-type": content_type or "application/octet-stream", "upsert": "false"},
            )
            public_url = supabase.storage.from_(settings.SUPABASE_STORAGE_BUCKET).get_public_url(object_name)
            uploaded_urls.append(public_url)
        except Exception as storage_error:
            logger.error(f"Failed uploading photo '{photo.filename}': {storage_error}")
            raise HTTPException(
                status_code=500,
                detail=(
                    "Failed to upload one or more claim photos. "
                    "Check SUPABASE_SERVICE_ROLE_KEY, bucket name, and storage RLS policies."
                ),
            )

    return uploaded_urls


async def _parse_claim_submission(request: Request) -> tuple[ClaimSubmissionRequest, list[UploadFile]]:
    """Parse claim submission from either JSON or multipart form-data."""
    content_type = (request.headers.get("content-type") or "").lower()

    if "multipart/form-data" in content_type:
        form = await request.form()
        payload = {
            "policy_number": str(form.get("policy_number") or ""),
            "claimant_name": str(form.get("claimant_name") or ""),
            "claimant_email": str(form.get("claimant_email") or ""),
            "incident_type": str(form.get("incident_type") or ""),
            "incident_description": str(form.get("incident_description") or ""),
            "photo_urls": [],
        }
        try:
            parsed = ClaimSubmissionRequest(**payload)
        except ValidationError as validation_error:
            raise HTTPException(status_code=422, detail=validation_error.errors())
        files = [file for file in form.getlist("photos") if hasattr(file, "filename") and hasattr(file, "read")]
        return parsed, files

    try:
        payload = await request.json()
    except Exception as json_error:
        raise HTTPException(status_code=400, detail=f"Invalid request payload: {json_error}")

    try:
        parsed = ClaimSubmissionRequest(**payload)
    except ValidationError as validation_error:
        raise HTTPException(status_code=422, detail=validation_error.errors())
    return parsed, []


@router.post("", response_model=ClaimResultResponse)
async def submit_claim(request: Request) -> ClaimResultResponse:
    """Submit a new insurance claim for adjudication.
    
    Runs the complete LangGraph pipeline:
    intake → policy_verification → damage_assessment → fraud_detection → adjudication → communication
    
    Returns full adjudication result including decision, payout amount, and email draft.
    """
    
    claim_request, photo_files = await _parse_claim_submission(request)
    logger.info(f"Received claim submission for policy {claim_request.policy_number}")
    
    # Generate claim ID
    claim_id = str(uuid.uuid4())
    
    try:
        uploaded_photo_urls = await _upload_claim_photos(claim_id, photo_files)
        all_photo_urls = claim_request.photo_urls + uploaded_photo_urls

        # Prepare initial state for pipeline
        initial_state = {
            "policy_number": claim_request.policy_number,
            "claimant_name": claim_request.claimant_name,
            "claimant_email": claim_request.claimant_email,
            "incident_type": claim_request.incident_type,
            "incident_description": claim_request.incident_description,
            "photo_urls": all_photo_urls,
            # Initialize optional fields
            "policy_valid": None,
            "policy_holder_name": None,
            "coverage_type": None,
            "coverage_limit": None,
            "deductible": None,
            "damage_description": None,
            "estimated_repair_cost": None,
            "damage_severity": None,
            "fraud_risk": None,
            "fraud_flags": None,
            "decision": None,
            "decision_reason": None,
            "payout_amount": None,
            "email_draft": None,
            "error": None,
        }
        
        # Run pipeline
        logger.info(f"Running pipeline for claim {claim_id}")
        final_state = pipeline.invoke(initial_state)
        
        # Check for pipeline errors
        if final_state.get("error"):
            logger.warning(f"Pipeline error for claim {claim_id}: {final_state.get('error')}")
            # Don't raise - return error in response
        
        # Save claim to Supabase
        logger.info(f"Saving claim {claim_id} to Supabase")
        email_subject = f"Claim Update: {final_state.get('decision', 'pending').upper()} ({claim_request.policy_number})"
        email_sent = _send_claim_email(
            recipient_email=claim_request.claimant_email,
            subject=email_subject,
            body=final_state.get("email_draft") or "",
        )

        claim_data = {
            "id": claim_id,
            "policy_number": claim_request.policy_number,
            "claimant_name": claim_request.claimant_name,
            "claimant_email": claim_request.claimant_email,
            "incident_type": claim_request.incident_type,
            "incident_description": claim_request.incident_description,
            "photo_urls": all_photo_urls,
            "policy_valid": final_state.get("policy_valid"),
            "policy_holder_name": final_state.get("policy_holder_name"),
            "coverage_type": final_state.get("coverage_type"),
            "coverage_limit": final_state.get("coverage_limit"),
            "deductible": final_state.get("deductible"),
            "damage_description": final_state.get("damage_description"),
            "estimated_repair_cost": final_state.get("estimated_repair_cost"),
            "damage_severity": final_state.get("damage_severity"),
            "fraud_risk": final_state.get("fraud_risk"),
            "fraud_flags": final_state.get("fraud_flags", []),
            "decision": final_state.get("decision"),
            "decision_reason": final_state.get("decision_reason"),
            "payout_amount": final_state.get("payout_amount"),
            "email_draft": final_state.get("email_draft"),
        }
        
        # Insert into database
        try:
            supabase.table("claims").insert(claim_data).execute()
            logger.info(f"Claim {claim_id} saved successfully")
        except Exception as db_error:
            logger.error(f"Database error saving claim: {str(db_error)}")
            # Continue - don't fail the response
        
        # Return result
        result = ClaimResultResponse(
            claim_id=claim_id,
            policy_number=claim_request.policy_number,
            claimant_name=claim_request.claimant_name,
            claimant_email=claim_request.claimant_email,
            incident_type=claim_request.incident_type,
            policy_valid=final_state.get("policy_valid"),
            policy_holder_name=final_state.get("policy_holder_name"),
            coverage_type=final_state.get("coverage_type"),
            coverage_limit=final_state.get("coverage_limit"),
            deductible=final_state.get("deductible"),
            damage_description=final_state.get("damage_description"),
            estimated_repair_cost=final_state.get("estimated_repair_cost"),
            damage_severity=final_state.get("damage_severity"),
            fraud_risk=final_state.get("fraud_risk"),
            fraud_flags=final_state.get("fraud_flags"),
            decision=final_state.get("decision"),
            decision_reason=final_state.get("decision_reason"),
            payout_amount=final_state.get("payout_amount"),
            email_draft=final_state.get("email_draft"),
            email_sent=email_sent,
            created_at=datetime.utcnow(),
            error=final_state.get("error"),
        )

        # Keep a runtime fallback copy so history works even if DB table is missing.
        LOCAL_CLAIMS_CACHE.insert(0, result.model_dump())
        if len(LOCAL_CLAIMS_CACHE) > 200:
            LOCAL_CLAIMS_CACHE.pop()
        
        logger.info(f"Claim {claim_id} completed with decision: {final_state.get('decision')}")
        return result
        
    except Exception as e:
        logger.error(f"Error processing claim: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing claim: {str(e)}")


@router.get("", response_model=ClaimsHistoryResponse)
async def get_claims_history(limit: int = 50, offset: int = 0) -> ClaimsHistoryResponse:
    """Retrieve claims history.
    
    Returns list of all submitted claims with their decisions.
    """
    
    logger.info(f"Retrieving claims history (limit={limit}, offset={offset})")
    
    try:
        # Query claims table
        response = supabase.table("claims")\
            .select("*")\
            .order("created_at", desc=True)\
            .range(offset, offset + limit - 1)\
            .execute()
        
        claims_data = response.data if response.data else []
        
        # Convert to response models
        claims = [_build_claim_response(claim) for claim in claims_data]

        if not claims and LOCAL_CLAIMS_CACHE:
            logger.info("Using local runtime claims cache for history response")
            cached = [_build_claim_response(claim) for claim in LOCAL_CLAIMS_CACHE]
            return ClaimsHistoryResponse(claims=cached[:limit], total_count=len(cached))
        
        # Get total count
        count_response = supabase.table("claims").select("count", count="exact").execute()
        total_count = count_response.count if hasattr(count_response, 'count') else len(claims)
        
        logger.info(f"Retrieved {len(claims)} claims")
        return ClaimsHistoryResponse(claims=claims, total_count=total_count)
        
    except Exception as e:
        logger.error(f"Error retrieving claims history: {str(e)}")
        if _is_missing_claims_table_error(e):
            logger.warning("Claims table not found; returning runtime cached history")
            cached = [_build_claim_response(claim) for claim in LOCAL_CLAIMS_CACHE]
            return ClaimsHistoryResponse(claims=cached[:limit], total_count=len(cached))
        raise HTTPException(status_code=500, detail=f"Error retrieving claims: {str(e)}")


@router.get("/{claim_id}", response_model=ClaimResultResponse)
async def get_claim_detail(claim_id: str) -> ClaimResultResponse:
    """Get detailed information about a specific claim."""
    
    logger.info(f"Retrieving claim detail for {claim_id}")
    
    try:
        response = supabase.table("claims")\
            .select("*")\
            .eq("id", claim_id)\
            .execute()
        
        if not response.data or len(response.data) == 0:
            raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found")
        
        claim = response.data[0]
        
        result = ClaimResultResponse(
            claim_id=claim.get("id"),
            policy_number=claim.get("policy_number"),
            claimant_name=claim.get("claimant_name"),
            claimant_email=claim.get("claimant_email", ""),
            incident_type=claim.get("incident_type"),
            policy_valid=claim.get("policy_valid"),
            policy_holder_name=claim.get("policy_holder_name"),
            coverage_type=claim.get("coverage_type"),
            coverage_limit=claim.get("coverage_limit"),
            deductible=claim.get("deductible"),
            damage_description=claim.get("damage_description"),
            estimated_repair_cost=claim.get("estimated_repair_cost"),
            damage_severity=claim.get("damage_severity"),
            fraud_risk=claim.get("fraud_risk"),
            fraud_flags=claim.get("fraud_flags"),
            decision=claim.get("decision"),
            decision_reason=claim.get("decision_reason"),
            payout_amount=claim.get("payout_amount"),
            email_draft=claim.get("email_draft"),
            email_sent=claim.get("email_sent"),
            created_at=claim.get("created_at"),
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving claim detail: {str(e)}")
        if _is_missing_claims_table_error(e):
            for cached_claim in LOCAL_CLAIMS_CACHE:
                cached_id = cached_claim.get("claim_id") or cached_claim.get("id")
                if cached_id == claim_id:
                    return _build_claim_response(cached_claim)
            raise HTTPException(status_code=404, detail="Claim not found in runtime cache (claims table is not initialized)")
        raise HTTPException(status_code=500, detail=f"Error retrieving claim: {str(e)}")
