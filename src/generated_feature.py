from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

router = APIRouter()

class CustomerProfile(BaseModel):
    customer_id: str = Field(..., description="Unique identifier for the customer")
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    email: EmailStr
    phone: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = None
    updated_at: Optional[datetime] = None

class CustomerProfileUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, min_length=1, max_length=50)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = None

# In-memory storage for demonstration (replace with database in production)
_customer_db = {
    "cust-123": CustomerProfile(
        customer_id="cust-123",
        first_name="John",
        last_name="Doe",
        email="john.doe@example.com",
        phone="+1234567890",
        address="123 Main St, City, Country",
        updated_at=datetime.utcnow()
    )
}

@router.get("/customers/{customer_id}", response_model=CustomerProfile, status_code=status.HTTP_200_OK)
async def get_customer_profile(customer_id: str):
    """
    Retrieve a customer's profile by customer_id.
    """
    if customer_id not in _customer_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer profile not found"
        )
    return _customer_db[customer_id]

@router.put("/customers/{customer_id}", response_model=CustomerProfile, status_code=status.HTTP_200_OK)
async def update_customer_profile(customer_id: str, update_data: CustomerProfileUpdate):
    """
    Update a customer's profile with provided fields.
    """
    if customer_id not in _customer_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer profile not found"
        )

    current_profile = _customer_db[customer_id]
    update_dict = update_data.dict(exclude_unset=True)

    if "email" in update_dict:
        # Ensure email is not already taken by another customer
        for cid, profile in _customer_db.items():
            if cid != customer_id and profile.email == update_dict["email"]:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Email is already in use by another customer"
                )

    updated_profile = current_profile.copy(update=update_dict)
    updated_profile.updated_at = datetime.utcnow()
    _customer_db[customer_id] = updated_profile

    return updated_profile