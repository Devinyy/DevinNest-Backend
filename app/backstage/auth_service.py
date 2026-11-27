from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.models import User


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def validate_password_policy(password: str) -> bool:
    encoded = password.encode("utf-8")
    return len(encoded) >= 12 and len(encoded) <= 72


def initialize_admin_account(db: Session, initial_password: str | None) -> User:
    admin = db.query(User).filter(User.username == "admin").first()
    if admin:
        return admin

    if not initial_password:
        raise ValueError("INITIAL_ADMIN_PASSWORD must be configured before creating the admin account")
    if not validate_password_policy(initial_password):
        raise ValueError("INITIAL_ADMIN_PASSWORD must be between 12 and 72 UTF-8 bytes")

    admin = User(
        username="admin",
        password_hash=pwd_context.hash(initial_password),
        avatar="/static/avator.png",
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin
