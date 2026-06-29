"""Damage assessment node — analyzes photos and estimates repair costs."""
import logging
import json
from pathlib import Path
from openai import OpenAI
from app.config import settings

logger = logging.getLogger(__name__)

# Initialize OpenAI client
client = OpenAI(api_key=settings.OPENAI_API_KEY, base_url=settings.OPENAI_BASE_URL)


def damage_assessment_node(state: dict) -> dict:
    """Analyze damage photos using GPT-4o vision and estimate repair costs.
    
    Uses GPT-4o's vision capability to evaluate damage photos and return
    damage description, estimated repair cost, and severity level.
    """
    
    # Check for upstream errors
    if state.get("error"):
        return {}
    
    photo_urls = state.get("photo_urls", [])
    
    logger.info(f"Starting damage assessment with {len(photo_urls)} photos")
    
    # If no photos provided, return defaults
    if not photo_urls:
        logger.warning("No photos provided for damage assessment")
        return {
            "damage_description": "No photos provided",
            "estimated_repair_cost": 0.0,
            "damage_severity": "low"
        }
    
    try:
        # Load system prompt
        prompt_path = Path(__file__).parent.parent / "prompts" / "damage_assessment_system.txt"
        if prompt_path.exists():
            with open(prompt_path, "r") as f:
                system_prompt = f.read()
        else:
            system_prompt = "You are an expert vehicle damage assessor. Analyze the provided photos and estimate repair costs."
        
        # Build image content parts from photo URLs
        image_content = []
        for url in photo_urls:
            image_content.append({
                "type": "image_url",
                "image_url": {"url": url}
            })
        
        # Build messages for GPT-4o
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Analyze the damage in these photos and provide:\n1. damage_description: Brief description of damage\n2. estimated_repair_cost: Estimated repair cost in USD (numeric value only)\n3. damage_severity: 'low', 'medium', or 'high'\n\nRespond with ONLY valid JSON, no markdown."
                    }
                ] + image_content
            }
        ]
        
        # Call OpenAI with vision
        response = client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=messages,
            temperature=0.2,
            max_tokens=1024
        )
        
        response_text = response.choices[0].message.content.strip()
        
        # Strip markdown fences if present
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        if response_text.endswith("```"):
            response_text = response_text.rsplit("```", 1)[0]
        
        # Parse JSON response
        damage_data = json.loads(response_text)
        
        logger.info(f"Damage assessment complete: ${damage_data.get('estimated_repair_cost', 0)}")
        
        return {
            "damage_description": damage_data.get("damage_description", "Unable to assess damage"),
            "estimated_repair_cost": float(damage_data.get("estimated_repair_cost", 0)),
            "damage_severity": damage_data.get("damage_severity", "medium").lower()
        }
        
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse damage assessment JSON: {str(e)}")
        return {
            "damage_description": "Error processing photos",
            "estimated_repair_cost": 0.0,
            "damage_severity": "medium"
        }
    except Exception as e:
        logger.error(f"Error in damage assessment: {str(e)}")
        return {
            "damage_description": "Damage analysis temporarily unavailable. Please retry.",
            "estimated_repair_cost": 0.0,
            "damage_severity": "medium"
        }
