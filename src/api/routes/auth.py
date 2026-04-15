"""Authentication routes — login / logout / profile."""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from src.core.auth import create_access_token, verify_password
from src.core.config import settings

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str


@router.post("/login", response_model=LoginResponse)
async def login(payload: LoginRequest) -> LoginResponse:
    """Authenticate with username + password, return JWT."""
    if (
        payload.username != settings.admin_username
        or not verify_password(payload.password, settings.admin_password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    token = create_access_token(subject=payload.username)
    return LoginResponse(access_token=token, username=payload.username)


@router.get("/me")
async def me(username: str = __import__("fastapi").Depends(__import__("src.core.auth", fromlist=["require_auth"]).require_auth)):
    """Return current authenticated user info."""
    return {"username": username}


