import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class SchoolInfoSchema(BaseModel):
    id: int = Field(..., gt=0, description="Unique identifier of the school")
    name: str = Field(
        ..., min_length=2, max_length=150, description="Name of the school"
    )
    email: EmailStr = Field(
        ..., max_length=254, description="Email address of the school"
    )
    phone_number: str = Field(
        ..., min_length=7, max_length=32, description="Phone number of the school"
    )
    created_at: datetime.datetime = Field(
        ..., description="Timestamp of when the school was created"
    )
    updated_at: datetime.datetime = Field(
        ..., description="Timestamp of when the school was last updated"
    )

    model_config = ConfigDict(from_attributes=True)


SchoolInfoResponse = SchoolInfoSchema
