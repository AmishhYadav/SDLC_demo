import hashlib
import os
from datetime import datetime
from typing import Dict

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr, Field, ValidationError, validator

router = APIRouter()

# In a real application, this would be a database or a more robust storage solution.
# For demonstration purposes, we'll use a simple in-memory dictionary.
# Key: email, Value: user_data
_users_db: Dict[EmailStr, Dict] = {}

class UserCreate(BaseModel):
    """
    Pydantic model for user registration input.
    """
    name: str = Field(..., min_length=2, max_length=100, example="John Doe")
    email: EmailStr = Field(..., example="john.doe@example.com")
    password: str = Field(..., min_length=8, max_length=64, example="SecureP@ssw0rd!")

    @validator('password')
    def password_strength(cls, v):
        """
        Validates password strength.
        Requires at least one uppercase, one lowercase, one digit, and one special character.
        """
        if not any(char.isupper() for char in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(char.islower() for char in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(char.isdigit() for char in v):
            raise ValueError('Password must contain at least one digit')
        if not any(not char.isalnum() for char in v):
            raise ValueError('Password must contain at least one special character')
        return v

class UserResponse(BaseModel):
    """
    Pydantic model for user response output, excluding sensitive information like password hash.
    """
    user_id: str = Field(..., example="a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6")
    name: str = Field(..., example="John Doe")
    email: EmailStr = Field(..., example="john.doe@example.com")
    created_at: datetime = Field(..., example="2023-10-27T10:00:00.000000")

def hash_password(password: str) -> str:
    """
    Hashes a password using SHA-256 with a random salt.
    In a real application, bcrypt or Argon2 should be used.
    """
    salt = os.urandom(16)  # Generate a random 16-byte salt
    hashed_password = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt,
        100000  # Number of iterations, adjust for security vs performance
    )
    return f"{salt.hex()}:{hashed_password.hex()}"

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Registers a new user with a unique email, name, and a strong password."
)
async def register_user(user_data: UserCreate):
    """
    Registers a new user in the system.

    Args:
        user_data (UserCreate): The user registration data including name, email, and password.

    Returns:
        UserResponse: The newly created user's public information.

    Raises:
        HTTPException:
            - 409 Conflict if a user with the provided email already exists.
            - 500 Internal Server Error for unexpected issues during user creation.
    """
    try:
        if user_data.email in _users_db:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this email already exists."
            )

        hashed_pw = hash_password(user_data.password)
        user_id = hashlib.sha256(user_data.email.encode('utf-8')).hexdigest() # Simple unique ID

        new_user = {
            "user_id": user_id,
            "name": user_data.name,
            "email": user_data.email,
            "password_hash": hashed_pw,  # Store the hash, not the plain password
            "created_at": datetime.utcnow()
        }

        _users_db[user_data.email] = new_user

        # Return a UserResponse model, excluding the password_hash
        return UserResponse(
            user_id=new_user["user_id"],
            name=new_user["name"],
            email=new_user["email"],
            created_at=new_user["created_at"]
        )

    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=e.errors()
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        # Log the error for debugging purposes in a real application
        print(f"An unexpected error occurred: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during user registration."
        )