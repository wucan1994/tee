from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AdminLoginRequest(BaseModel):
    username: str
    password: str


class WxLoginRequest(BaseModel):
    code: str


class UserInfo(BaseModel):
    id: int
    openid: str
    nickname: str | None
    avatar: str | None
    phone: str | None

    model_config = {"from_attributes": True}
