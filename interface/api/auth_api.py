"""
AI Judge System — Auth API
JWT asosida autentifikatsiya
"""

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
import hashlib
import hmac
import time
import uuid
import json
import base64

router  = APIRouter(prefix="/api/v1/auth", tags=["auth"])
security = HTTPBearer()

SECRET_KEY = "ai-judge-secret-change-in-production"

# ─── Modellar ────────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    username: str
    password: str
    role:     str = "analyst"    # admin | judge | analyst | viewer

class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    expires_in:   int = 3600
    user_id:      str
    role:         str

class UserInfo(BaseModel):
    user_id:  str
    username: str
    role:     str
    iat:      float

# ─── Mock foydalanuvchilar (real tizimda DB dan) ──────────────────────────────

MOCK_USERS = {
    "admin": {"password": "admin123", "role": "admin"},
    "judge": {"password": "judge123", "role": "judge"},
    "analyst": {"password": "analyst123", "role": "analyst"},
}

# ─── JWT (soddalashtirilgan) ──────────────────────────────────────────────────

def create_token(user_id: str, username: str, role: str) -> str:
    payload = {
        "user_id":  user_id,
        "username": username,
        "role":     role,
        "iat":      time.time(),
        "exp":      time.time() + 3600,
    }
    data    = base64.b64encode(json.dumps(payload).encode()).decode()
    sig     = hmac.new(SECRET_KEY.encode(), data.encode(), hashlib.sha256).hexdigest()
    return f"{data}.{sig}"

def verify_token(token: str) -> Optional[dict]:
    try:
        data, sig = token.rsplit(".", 1)
        expected  = hmac.new(SECRET_KEY.encode(), data.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return None
        payload = json.loads(base64.b64decode(data).decode())
        if payload["exp"] < time.time():
            return None
        return payload
    except Exception:
        return None

# ─── Dependency ───────────────────────────────────────────────────────────────

async def current_user(creds: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    payload = verify_token(creds.credentials)
    if not payload:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token noto'g'ri yoki muddati o'tgan")
    return payload

async def require_role(*roles: str):
    async def checker(user: dict = Depends(current_user)):
        if user["role"] not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Ruxsat yo'q")
        return user
    return checker

# ─── Endpointlar ──────────────────────────────────────────────────────────────

@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest):
    user = MOCK_USERS.get(req.username)
    if not user or user["password"] != req.password:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Login yoki parol noto'g'ri")

    user_id = str(uuid.uuid4())
    token   = create_token(user_id, req.username, user["role"])

    return TokenResponse(
        access_token = token,
        user_id      = user_id,
        role         = user["role"],
    )

@router.get("/me")
async def me(user: dict = Depends(current_user)):
    return user

@router.post("/logout")
async def logout():
    # Real tizimda token blacklist ga qo'shiladi
    return {"message": "Muvaffaqiyatli chiqildi"}
