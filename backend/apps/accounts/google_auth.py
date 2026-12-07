"""Google sign-in: checks the ID token the app got from Google and returns its claims."""
import logging
import os
import re

logger = logging.getLogger(__name__)

USERNAME_RE = re.compile(r"^[A-Za-z0-9_.]{3,24}$")


def allowed_client_ids() -> list[str]:
    """OAuth client ids whose tokens we accept (the Web client used as serverClientId)."""
    return [c.strip() for c in os.getenv("GOOGLE_CLIENT_IDS", "").split(",") if c.strip()]


def verify_id_token(token: str) -> dict | None:
    """Claims of a valid Google ID token issued for one of our client ids, else None."""
    client_ids = allowed_client_ids()
    if not token or not client_ids:
        return None
    try:
        from google.auth.transport import requests as google_requests
        from google.oauth2 import id_token

        claims = id_token.verify_oauth2_token(token, google_requests.Request(), audience=None)
    except Exception:
        logger.info("Google ID token rejected", exc_info=True)
        return None
    if claims.get("aud") not in client_ids:
        return None
    if claims.get("iss") not in ("accounts.google.com", "https://accounts.google.com"):
        return None
    if not claims.get("sub") or not claims.get("email") or not claims.get("email_verified"):
        return None
    return claims


def suggest_username(claims: dict, taken) -> str:
    """A free username built from the Google email ("ali.karimov@gmail.com" -> "ali.karimov")."""
    base = re.sub(r"[^A-Za-z0-9_.]", "", claims.get("email", "").split("@")[0])[:20] or "detective"
    if len(base) < 3:
        base = f"{base}_cactus"[:20]
    candidate = base
    n = 1
    while taken(candidate):
        n += 1
        candidate = f"{base[:20]}{n}"
    return candidate
