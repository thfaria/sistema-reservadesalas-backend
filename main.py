from fastapi import FastAPI
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
import os

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY") # Chave secreta para criação do token de senha
ALGORITHM = os.getenv("ALGORITHM") # Algoritmo de criptografia do token de autenticação
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")) # Tempo de expiração do token de autenticação em minutos

app = FastAPI()

origins = [
    "http://127.0.0.1:5173",
    "http://localhost:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login_form") # Rota para login via formulário

from auth_routes import auth_router
from rooms_routes import rooms_router
from meetings_routes import meetings_router

app.include_router(auth_router)
app.include_router(rooms_router)
app.include_router(meetings_router)


# Comando pra executar o servidor: uvicorn main:app --reload