from pydantic import BaseModel
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

hashpass = PasswordHash([Argon2Hasher()])



def hash_password(password: str) -> str:
    return hashpass.hash(password)

def verify_password(password_raw: str, password_hash: str) -> bool:
    return hashpass.verify(password_raw, password_hash)


class UserLogin(BaseModel):
    username: str
    password: str