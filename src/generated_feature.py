import os
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, HTTPException, status
from jose import jwt
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr

# --- Configuration ---
# In a production environment, these should be loaded from environment variables
# or a secure configuration management system.
# For demonstration, a default value is provided.
SECRET_KEY = os.getenv("SECRET_KEY", "your-super-secret-key-please-change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# --- Password Hashing Context ---
pwd_context = CryptContext(schemes=["bcrypt"],