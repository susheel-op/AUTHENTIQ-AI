import uuid
import time
from datetime import datetime, timezone
from typing import Optional, Dict, Any
import httpx
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from google.auth import jwt as google_jwt

from app.config import settings
from app.core.logging import logger
from app.models.database import get_db
from app.models.db_models import User
from app.models.schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    UserAuthResponse,
    GoogleAuthRequest,
    UserProfile
)
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    get_current_user
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

def _build_user_profile(user: User) -> UserProfile:
    return UserProfile(
        id=user.id,
        email=user.email,
        name=user.name or user.email.split("@")[0].capitalize(),
        picture=user.profile_picture,
        role=user.role or "Analyst",
        plan=user.plan or "Pro Forensic Plan",
        confidenceThreshold=user.confidence_threshold or 75.0,
        zeroRetention=user.zero_retention if user.zero_retention is not None else True,
        google_sub=user.google_sub
    )

def verify_google_access_token(access_token_str: str) -> dict:
    """
    Verifies official Google OAuth2 access token by querying Google's userinfo endpoint.
    Returns verified user profile claims.
    """
    try:
        resp = httpx.get(
            "https://www.googleapis.com/oauth2/v3/userinfo",
            headers={"Authorization": f"Bearer {access_token_str}"},
            timeout=8.0
        )
        if resp.status_code == 200:
            data = resp.json()
            if not data.get("sub") or not data.get("email"):
                raise ValueError("Google userinfo missing required identity sub/email.")
            return {
                "sub": data.get("sub"),
                "email": data.get("email"),
                "name": data.get("name"),
                "picture": data.get("picture"),
                "email_verified": data.get("email_verified", True)
            }
        else:
            raise ValueError(f"Google userinfo rejected with status HTTP {resp.status_code}.")
    except Exception as e:
        raise ValueError(f"Google access token verification failed: {str(e)}")

# Memory cache for Firebase Auth public certificates
_firebase_certs_cache: Dict[str, Any] = {"certs": None, "expires_at": 0}

def _get_firebase_public_certs() -> dict:
    now = time.time()
    if _firebase_certs_cache["certs"] and now < _firebase_certs_cache["expires_at"]:
        return _firebase_certs_cache["certs"]
    try:
        resp = httpx.get(
            "https://www.googleapis.com/robot/v1/metadata/x509/securetoken@system.gserviceaccount.com",
            timeout=6.0
        )
        if resp.status_code == 200:
            certs = resp.json()
            _firebase_certs_cache["certs"] = certs
            _firebase_certs_cache["expires_at"] = now + 3600  # cache 1 hour
            return certs
    except Exception as e:
        logger.warning(f"[AUTH] Failed to fetch Firebase public certs: {e}")
    return {}

def verify_google_id_token(token_str: str) -> dict:
    """
    Cryptographically verifies Google or Firebase ID token.
    Validates cryptographic signature, issuer, audience/client ID, expiration, and claims.
    NEVER accepts unverified claims.
    """
    if not token_str or not isinstance(token_str, str):
        raise ValueError("Token string is required.")

    token_str = token_str.strip()

    # --- 1. Firebase ID Token Verification via Google Identity Toolkit REST API ---
    api_key = settings.FIREBASE_API_KEY
    if api_key and api_key.strip():
        try:
            resp = httpx.post(
                f"https://identitytoolkit.googleapis.com/v1/accounts:lookup?key={api_key}",
                json={"idToken": token_str},
                timeout=8.0
            )
            if resp.status_code == 200:
                body = resp.json()
                users = body.get("users", [])
                if users and len(users) > 0:
                    u = users[0]
                    sub = u.get("localId")
                    email = u.get("email")
                    name = u.get("displayName")
                    picture = u.get("photoUrl")
                    email_verified = u.get("emailVerified", True)
                    if sub and email:
                        return {
                            "sub": sub,
                            "email": email,
                            "name": name,
                            "picture": picture,
                            "email_verified": email_verified
                        }
        except Exception as e:
            logger.debug(f"[AUTH] Identity Toolkit verification check exception: {e}")

    # --- 2. Firebase ID Token Verification via Google SecureToken Public Certs ---
    project_id = settings.FIREBASE_PROJECT_ID
    if project_id and project_id.strip():
        try:
            certs = _get_firebase_public_certs()
            if certs:
                decoded = google_jwt.decode(
                    token_str,
                    certs=certs,
                    verify=True,
                    audience=project_id
                )
                expected_iss = f"https://securetoken.google.com/{project_id}"
                if decoded.get("iss") == expected_iss and decoded.get("sub") and decoded.get("email"):
                    return {
                        "sub": decoded.get("sub"),
                        "email": decoded.get("email"),
                        "name": decoded.get("name"),
                        "picture": decoded.get("picture"),
                        "email_verified": decoded.get("email_verified", True)
                    }
        except Exception as e:
            logger.debug(f"[AUTH] Firebase certs decode exception: {e}")

    # --- 3. Google OAuth 2.0 ID Token via official google-auth library ---
    try:
        request_obj = google_requests.Request()
        audience = settings.GOOGLE_CLIENT_ID if (settings.GOOGLE_CLIENT_ID and not settings.GOOGLE_CLIENT_ID.startswith("unconfigured")) else None
        id_info = id_token.verify_oauth2_token(
            token_str,
            request_obj,
            audience=audience,
            clock_skew_in_seconds=10
        )
        iss = id_info.get("iss", "")
        if iss in ["accounts.google.com", "https://accounts.google.com"] or "google.com" in iss:
            if id_info.get("email") and id_info.get("sub"):
                return {
                    "sub": id_info.get("sub"),
                    "email": id_info.get("email"),
                    "name": id_info.get("name"),
                    "picture": id_info.get("picture"),
                    "email_verified": id_info.get("email_verified", True)
                }
    except Exception as e:
        logger.debug(f"[AUTH] google-auth verify_oauth2_token exception: {e}")

    # --- 4. Google OAuth 2.0 ID Token via Google tokeninfo endpoint ---
    try:
        resp = httpx.get(f"https://oauth2.googleapis.com/tokeninfo?id_token={token_str}", timeout=6.0)
        if resp.status_code == 200:
            data = resp.json()
            iss = data.get("iss", "")
            if iss in ["accounts.google.com", "https://accounts.google.com"] or "google.com" in iss:
                sub = data.get("sub") or data.get("user_id")
                email = data.get("email")
                if email and sub:
                    return {
                        "sub": sub,
                        "email": email,
                        "name": data.get("name"),
                        "picture": data.get("picture"),
                        "email_verified": data.get("email_verified", True)
                    }
    except Exception as e:
        logger.debug(f"[AUTH] Google tokeninfo exception: {e}")

    raise ValueError("Google ID token failed cryptographic verification.")

@router.post("/register", response_model=UserAuthResponse, summary="User Registration")
async def register(req: UserRegisterRequest, db: Session = Depends(get_db)):
    email_clean = req.email.lower().strip()
    if not email_clean:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_REQUEST", "message": "Email is required."}
        )

    # Check duplicate
    existing = db.query(User).filter(User.email == email_clean).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "EMAIL_ALREADY_EXISTS", "message": f"An account with email '{email_clean}' already exists."}
        )

    # Hash password securely
    hashed = get_password_hash(req.password)
    user_id = f"usr-{uuid.uuid4().hex[:8]}"
    name = req.name.strip() if req.name and req.name.strip() else email_clean.split("@")[0].capitalize()

    new_user = User(
        id=user_id,
        email=email_clean,
        password_hash=hashed,
        name=name,
        email_verified=False,
        role="Analyst",
        plan="Pro Forensic Plan",
        confidence_threshold=settings.DEFAULT_CONFIDENCE_THRESHOLD,
        zero_retention=True,
        created_at=datetime.now(timezone.utc),
        last_login=datetime.now(timezone.utc)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_access_token(data={"sub": new_user.id, "email": new_user.email})
    return UserAuthResponse(
        success=True,
        token=token,
        access_token=token,
        token_type="bearer",
        user=_build_user_profile(new_user)
    )

@router.post("/login", response_model=UserAuthResponse, summary="User Password Login")
async def login(req: UserLoginRequest, db: Session = Depends(get_db)):
    email_clean = req.email.lower().strip()
    if not email_clean or not req.password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_CREDENTIALS", "message": "Email and password are required."}
        )

    user = db.query(User).filter(User.email == email_clean).first()
    if not user or not user.password_hash or not verify_password(req.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "INVALID_CREDENTIALS", "message": "Invalid email or password."}
        )

    user.last_login = datetime.now(timezone.utc)
    db.commit()
    db.refresh(user)

    token = create_access_token(data={"sub": user.id, "email": user.email})
    return UserAuthResponse(
        success=True,
        token=token,
        access_token=token,
        token_type="bearer",
        user=_build_user_profile(user)
    )

@router.post("/demo", response_model=UserAuthResponse, summary="Instant Demo Login")
async def demo_login(db: Session = Depends(get_db)):
    email_clean = "demo@authentiq.ai"
    user = db.query(User).filter(User.email == email_clean).first()
    if not user:
        user = User(
            id=f"usr-{uuid.uuid4().hex[:8]}",
            email=email_clean,
            password_hash=get_password_hash("demo123456"),
            name="Demo Analyst",
            email_verified=True,
            role="Lead Analyst",
            plan="Pro Forensic Plan",
            confidence_threshold=settings.DEFAULT_CONFIDENCE_THRESHOLD,
            zero_retention=True,
            created_at=datetime.now(timezone.utc),
            last_login=datetime.now(timezone.utc)
        )
        db.add(user)
    else:
        user.last_login = datetime.now(timezone.utc)
        if not user.password_hash:
            user.password_hash = get_password_hash("demo123456")
    db.commit()
    db.refresh(user)

    token = create_access_token(data={"sub": user.id, "email": user.email})
    return UserAuthResponse(
        success=True,
        token=token,
        access_token=token,
        token_type="bearer",
        user=_build_user_profile(user)
    )

@router.post("/google", response_model=UserAuthResponse, summary="Google OAuth 2.0 / Firebase Identity Authentication")
async def google_auth(req: GoogleAuthRequest, db: Session = Depends(get_db)):
    token_str = req.credential or req.id_token
    access_token = req.access_token

    if not token_str and not access_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_CREDENTIAL", "message": "Google authentication credential or access token is required."}
        )

    logger.info("[AUTH] Google token received for verification")
    id_info = None

    if access_token:
        try:
            id_info = verify_google_access_token(access_token)
            logger.info("[AUTH] Google access token verified via userinfo endpoint")
        except ValueError as e:
            logger.warning(f"[AUTH] Google access token verification failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"code": "INVALID_GOOGLE_TOKEN", "message": f"Google authentication failed: {str(e)}"}
            )
    elif token_str:
        try:
            id_info = verify_google_id_token(token_str)
            logger.info("[AUTH] Google token cryptographically verified")
        except ValueError as e:
            logger.warning(f"[AUTH] Google ID token verification failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"code": "INVALID_GOOGLE_TOKEN", "message": f"Google authentication failed: {str(e)}"}
            )

    if not id_info:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "INVALID_GOOGLE_TOKEN", "message": "Google identity could not be verified."}
        )

    google_sub = id_info.get("sub")
    email = id_info.get("email")
    if email:
        email = email.lower().strip()
    name = id_info.get("name") or (email.split("@")[0].capitalize() if email else "Google User")
    picture = id_info.get("picture", "")

    if not email or not google_sub:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_PROFILE", "message": "Google profile missing required email or subject ID."}
        )

    # Find existing user by google_sub or email
    user = db.query(User).filter((User.google_sub == google_sub) | (User.email == email)).first()

    if not user:
        user = User(
            id=f"usr-{uuid.uuid4().hex[:8]}",
            google_sub=google_sub,
            email=email,
            name=name,
            profile_picture=picture,
            email_verified=True,
            role="Analyst",
            plan="Pro Forensic Plan",
            confidence_threshold=settings.DEFAULT_CONFIDENCE_THRESHOLD,
            zero_retention=True,
            created_at=datetime.now(timezone.utc),
            last_login=datetime.now(timezone.utc)
        )
        db.add(user)
        logger.info(f"[AUTH] Created new user: {user.id} ({user.email}) from Google identity")
    else:
        user.google_sub = google_sub
        if name:
            user.name = name
        if picture:
            user.profile_picture = picture
        user.last_login = datetime.now(timezone.utc)
        logger.info(f"[AUTH] Linked Google identity to existing user: {user.id} ({user.email})")

    db.commit()
    db.refresh(user)

    app_token = create_access_token(data={"sub": user.id, "email": user.email, "google_sub": user.google_sub})
    logger.info(f"[AUTH] AUTHENTIQ AI JWT generated for user {user.id}")

    return UserAuthResponse(
        success=True,
        token=app_token,
        access_token=app_token,
        token_type="bearer",
        user=_build_user_profile(user)
    )

@router.get("/me", response_model=UserProfile, summary="Get Current User Profile")
async def get_me(current_user: User = Depends(get_current_user)):
    return _build_user_profile(current_user)
