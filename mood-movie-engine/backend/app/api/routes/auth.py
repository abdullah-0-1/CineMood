"""
Authentication routes for the Mood Movie Engine.
Handles user registration and login.
No JWT required for these endpoints — they are the entry points.
"""
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.postgres import get_db
from app.db.neo4j_driver import Neo4jDriver
from app.models.user import User
from app.models.user_preference import UserPreference
from app.models.session import UserSession
from app.schemas.user import (
    TokenResponse,
    UserLoginRequest,
    UserPublicResponse,
    UserRegisterRequest,
)
from app.services.auth_service import AuthService

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
def register(request: UserRegisterRequest, db: Session = Depends(get_db)):
    """
    Register a new user account.

    Request body: { username, email, password }
    Response: { message: "Account created successfully." }

    Returns 400 if username or email is already in use.
    """
    service = AuthService(db)
    try:
        user = service.register(
            username=request.username,
            email=request.email,
            password=request.password,
        )
        # Mirror the new user in Neo4j for graph-based recommendations
        Neo4jDriver.create_user_node(user.id, user.username)
        return {"message": "Account created successfully.", "username": user.username}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/login", response_model=TokenResponse)
def login(request: UserLoginRequest, db: Session = Depends(get_db)):
    """
    Log in with email and password.

    Request body: { email, password }
    Response: { access_token, token_type: "bearer" }

    Returns 401 if credentials are invalid.
    """
    service = AuthService(db)
    try:
        token = service.login(email=request.email, password=request.password)
        return TokenResponse(access_token=token)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.get("/me")
def get_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Returns the current user's profile including preference counts
    and mood session history count. Protected — requires valid JWT.
    """
    likes_count     = db.query(UserPreference).filter_by(user_id=current_user.id, action="LIKED").count()
    watchlist_count = db.query(UserPreference).filter_by(user_id=current_user.id, action="WATCHLIST").count()
    sessions_count  = db.query(UserSession).filter_by(user_id=current_user.id).count()

    return {
        "id":              current_user.id,
        "username":        current_user.username,
        "email":           current_user.email,
        "created_at":      current_user.created_at.isoformat(),
        "likes_count":     likes_count,
        "watchlist_count": watchlist_count,
        "sessions_count":  sessions_count,
    }
