import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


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


class SchoolInfoUpdateSchema(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
        description="Name of the school",
    )
    email: EmailStr | None = Field(
        default=None,
        max_length=254,
        description="Email address of the school",
    )
    phone_number: str | None = Field(
        default=None,
        min_length=7,
        max_length=32,
        description="Phone number of the school",
    )

    model_config = ConfigDict(extra="forbid", from_attributes=True)

    @model_validator(mode="after")
    def require_at_least_one_field(self) -> "SchoolInfoUpdateSchema":
        if not any(
            value is not None for value in (self.name, self.email, self.phone_number)
        ):
            raise ValueError("At least one school field must be provided")
        return self
