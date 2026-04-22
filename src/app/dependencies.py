"""
FastAPI dependencies and injection
"""

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from src.utils.config import get_settings


async def verify_api_key(x_api_key: Annotated[str | None, Header()] = None) -> str:
    """
    Verify API key from request header.

    Args:
        x_api_key: API key from X-API-Key header

    Returns:
        Verified API key

    Raises:
        HTTPException: If API key is invalid
    """
    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key",
        )

    # Add actual API key validation logic
    # For now, just check it's not empty
    if not x_api_key.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )

    return x_api_key


async def get_current_settings():
    """Get current application settings."""
    return get_settings()
