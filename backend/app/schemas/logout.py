from pydantic import BaseModel, Field


class LogoutResponse(BaseModel):
    message: str = Field(..., example="Successfully logged out")
