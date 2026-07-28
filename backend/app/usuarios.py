import uuid
from typing import Optional
from fastapi import Depends, Request
from fastapi_users import BaseUserManager, FastAPIUsers, UUIDIDMixin, models
from fastapi_users.authentication import AuthenticationBackend, BearerTransport, JWTStrategy
from fastapi_users.db import SQLAlchemyUserDatabase
from db import get_user_db, Usuario

SECRET = "radioAM194"

# === 1. CLASE MANAGER (Solo contiene sus métodos nativos) ===
class ManagerUsuario(UUIDIDMixin, BaseUserManager[models.UP, models.ID]):
    reset_password_token_secret = SECRET
    verification_token_secret = SECRET

    async def on_after_register(self, user: Usuario, request: Optional[Request] = None):
        print(f"Usuario {user.id} se ha registrado.")

    async def on_after_forgot_password(self, user: Usuario, token: str, request: Optional[Request] = None):
        print(f"Usuario {user.id} ha solicitado un cambio de contraseña. Token: {token}")

    async def on_after_request_verify(self, user: Usuario, token: str, request: Optional[Request] = None):
        print(f"Usuario {user.id} ha solicitado verificar su cuenta. Token: {token}")


# === 2. VARIABLES GLOBALES (Alineadas a la izquierda para poder ser importadas) ===

async def get_manager_user(user_db: SQLAlchemyUserDatabase = Depends(get_user_db)):
    yield ManagerUsuario(user_db)

bearer_transport = BearerTransport(tokenUrl="auth/jwt/login")

def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(secret=SECRET, lifetime_seconds=3600)

authentication_backend = AuthenticationBackend(
    name="jwt",
    transport=bearer_transport,
    get_strategy=get_jwt_strategy,
)

fastapi_users = FastAPIUsers[Usuario, uuid.UUID](
    get_user_manager=get_manager_user,
    auth_backends=[authentication_backend],
)

current_user = fastapi_users.current_user(active=True)
