from authx import AuthX, AuthXConfig, TokenPayload
from pydantic import BaseModel



JWT__SECRET_KAY = 'JWT_SECRET_KAY_JWT_SECRET_KAY'
token_expire = 3600

config = AuthXConfig(JWT_SECRET_KEY=JWT__SECRET_KAY, JWT_ALGORITHM="HS256", JWT_ACCESS_TOKEN_EXPIRES=token_expire, JWT_TOKEN_LOCATION=["cookies"], JWT_ACCESS_COOKIE_NAME = "access_token")
config.JWT_COOKIE_CSRF_PROTECT = False #це треба вимкнути

authx = AuthX(config)