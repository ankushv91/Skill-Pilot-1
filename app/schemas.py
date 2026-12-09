from pydantic import BaseModel, EmailStr, Field


class UserRegistration(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
