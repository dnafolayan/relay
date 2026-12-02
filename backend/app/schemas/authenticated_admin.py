from pydantic import BaseModel, Field


class AuthenticatedAdmin(BaseModel):
    user_id: int = Field(..., description="The unique identifier of the user", gt=0)
    school_id: int = Field(..., description="The unique identifier of the school", gt=0)
