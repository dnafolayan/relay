from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.school_info import SchoolInfoSchema


class AdminInfoSchema(BaseModel):
    user_id: int = Field(..., gt=0, validation_alias="id")
    first_name: str = Field(..., min_length=2, max_length=50)
    last_name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr = Field(..., max_length=254)
    school: SchoolInfoSchema

    model_config = ConfigDict(from_attributes=True)
