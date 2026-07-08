"""
AuthService: User registration and authentication.
Passwords are hashed with bcrypt via passlib. JWTs are issued by security.py.
No HTTP concerns here — this is pure business logic that the auth routes call.
"""
import logging

from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.models.user import User

logger = logging.getLogger(__name__)


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """
    Handles user registration, login, and password operations.
    Injected with a SQLAlchemy session from FastAPI's get_db() dependency.
    """

    def __init__(self, db: Session):
        """
        Args:
            db: SQLAlchemy session scoped to the current request.
        """
        self.db = db

    def register(self, username: str, email: str, password: str) -> User:
        """
        Creates a new user account.

        Args:
            username: Unique display name.
            email: Unique email address.
            password: Plain text password (will be hashed immediately).

        Returns:
            The newly created User ORM object.

        Raises:
            ValueError: If username or email is already taken.
        """
        # Check uniqueness before hashing (fast fail)
        if self.db.query(User).filter(User.email == email.lower()).first():
            raise ValueError("This email address is already registered.")
        if self.db.query(User).filter(User.username == username).first():
            raise ValueError("This username is already taken.")

        hashed = pwd_context.hash(password)
        user = User(
            username=username,
            email=email.lower(),
            hashed_password=hashed,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        logger.info(f"[AuthService] New user registered: {username} ({email})")
        return user

    def login(self, email: str, password: str) -> str:
        """
        Validates credentials and returns a signed JWT.

        Args:
            email: User's email address.
            password: Plain text password to verify against stored hash.

        Returns:
            Signed JWT access token string.

        Raises:
            ValueError: If credentials are incorrect.
        """
        user = self.db.query(User).filter(User.email == email.lower()).first()
        if not user or not pwd_context.verify(password, user.hashed_password):
            raise ValueError("Invalid email or password.")

        token = create_access_token(data={"sub": str(user.id)})
        logger.info(f"[AuthService] User logged in: {user.username}")
        return token

    def verify_password(self, plain: str, hashed: str) -> bool:
        """Utility method for raw password verification."""
        return pwd_context.verify(plain, hashed)
