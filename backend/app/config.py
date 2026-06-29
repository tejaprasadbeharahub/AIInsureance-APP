"""Configuration management for backend application."""
import os
import logging
from urllib.parse import urlparse
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

logger = logging.getLogger(__name__)


def _get_env(*keys: str, default: str = "") -> str:
    """Return the first non-empty environment variable value from the provided keys."""
    for key in keys:
        value = os.getenv(key, "").strip()
        if value:
            return value
    return default


def _derive_supabase_url(database_url: str) -> str:
    """Derive Supabase project URL from a Supabase Postgres connection URL when possible."""
    if not database_url:
        return ""

    parsed = urlparse(database_url)
    username = parsed.username or ""

    # Supabase pooler usernames are usually in the format postgres.<project_ref>
    if "." in username:
        project_ref = username.split(".", 1)[1]
        if project_ref:
            return f"https://{project_ref}.supabase.co"

    return ""


class Settings:
    """Application settings loaded from environment variables."""

    # OpenAI Configuration
    OPENAI_API_KEY: str = _get_env("OPENAI_API_KEY", "LITELLM_API_KEY")
    OPENAI_BASE_URL: str = _get_env("OPENAI_BASE_URL", "LITELLM_PROXY_URL", default="https://api.openai.com/v1")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o")

    # Supabase Configuration
    _SUPABASE_DATABASE_URL: str = os.getenv("SUPABASE_DATABASE_URL", "")
    SUPABASE_URL: str = _get_env("SUPABASE_URL") or _derive_supabase_url(_SUPABASE_DATABASE_URL)
    # Backend should prefer service-role credentials for storage/database writes.
    SUPABASE_KEY: str = _get_env("SUPABASE_SERVICE_ROLE_KEY", "SUPABASE_ANON_KEY")
    SUPABASE_ANON_KEY: str = _get_env("SUPABASE_ANON_KEY")
    SUPABASE_STORAGE_BUCKET: str = os.getenv("SUPABASE_STORAGE_BUCKET", "claim-photos")

    # SMTP (optional) for sending generated claim emails
    SMTP_HOST: str = os.getenv("SMTP_HOST", "").strip()
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME: str = os.getenv("SMTP_USERNAME", "").strip()
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "").strip()
    SMTP_FROM_EMAIL: str = os.getenv("SMTP_FROM_EMAIL", "").strip()
    SMTP_USE_TLS: bool = os.getenv("SMTP_USE_TLS", "true").strip().lower() in {"1", "true", "yes", "on"}

    def __init__(self):
        """Validate required settings on initialization."""
        self.SUPABASE_STORAGE_BUCKET = self.SUPABASE_STORAGE_BUCKET.strip().lower()

        if not self.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        if not self.SUPABASE_URL:
            raise ValueError("SUPABASE_URL environment variable is required")
        if not self.SUPABASE_KEY:
            raise ValueError("SUPABASE_SERVICE_ROLE_KEY (preferred) or SUPABASE_ANON_KEY environment variable is required")

        logger.info(f"Config loaded: LLM_MODEL={self.LLM_MODEL}, SUPABASE_URL={self.SUPABASE_URL}")


# Initialize settings
settings = Settings()
