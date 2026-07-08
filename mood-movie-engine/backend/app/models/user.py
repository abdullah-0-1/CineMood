"""
SQLAlchemy ORM model for the users table.
Stores user credentials and profile information.
Passwords are NEVER stored in plain text — only bcrypt hashes.
"""
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String

from app.db.postgres import Base


class User(Base):
    """
    Represents a registered user of the Mood Movie Engine.

    Attributes:
        id: Auto-incrementing primary key.
        username: Unique display name chosen at registration.
        email: Unique email address used for login.
        hashed_password: bcrypt hash of the user's password.
        created_at: Timestamp of account creation (UTC).
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username!r}>"
