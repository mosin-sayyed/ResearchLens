from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.auth import UserSignup,UserLogin,UserOut,Token
from app.core.security import hashed_password, verify_password, create_access_token, decode_access_token

router=APIRouter(prefix="/auth",tags=["auth"])

ouath2_scheme=OAuth2PasswordBearer(tokenUrl="auth/login")
