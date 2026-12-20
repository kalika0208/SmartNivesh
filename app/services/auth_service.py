"""Register / login logic."""
from sqlalchemy.orm import Session

from app.models import User
from app.schemas import RegisterRequest
from app.security import hash_password, verify_password
from app.services.errors import AppError


def register_user(db: Session, data: RegisterRequest) -> User:
    email = data.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise AppError("This email is already registered", 409)
    user = User(
        name=data.name.strip(),
        email=email,
        password_hash=hash_password(data.password),
        age=data.age,
        risk_profile=data.risk_profile,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, email: str, password: str) -> User:
    user = db.query(User).filter(User.email == email.strip().lower()).first()
    if not user or not verify_password(password, user.password_hash):
        raise AppError("Invalid email or password", 401)
    return user
