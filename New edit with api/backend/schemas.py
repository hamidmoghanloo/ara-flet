
from pydantic import BaseModel, Field, EmailStr


# REGISTER

class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    age: int = Field(ge=1, le=120)
    email: EmailStr
    password: str = Field(min_length=8)


class RegisterResponse(BaseModel):
    message: str


# LOGIN

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class LoginResponse(BaseModel):
    message: str
    user_id: int
    name: str
    age: int
    email: EmailStr

class UpdateProfileRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    age: int = Field(ge=1, le=120)
    email: EmailStr


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)
