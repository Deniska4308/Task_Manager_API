from authx import AuthX, AuthXConfig
from authx import TokenPayload
from pydantic import BaseModel



JWT__SECRET_KAY = 'JWT_SECRET_KAY_JWT_SECRET_KAY'
token_expire = 1800

config = AuthXConfig(JWT_SECRET_KEY=JWT__SECRET_KAY, JWT_ALGORITHM="HS256", JWT_ACCESS_TOKEN_EXPIRES=token_expire, JWT_TOKEN_LOCATION=["cookies"], JWT_ACCESS_COOKIE_NAME = "access_token")

authx = AuthX(config)