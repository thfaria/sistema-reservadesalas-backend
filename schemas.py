from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import pytz

class UsuarioSchema(BaseModel):
    nome: str
    email: str
    senha: str
    ativo: Optional[bool] = True
    admin: Optional[bool] = False

    class Config:
        from_attributes = True

class LoginSchema(BaseModel):
    email: str
    senha: str

    class Config:
        from_attributes = True

class ReservaSchema(BaseModel):
    reuniao_id: int
    sala_id: int
    sala_nome: str
    usuario_id: int
    usuario_nome: str
    data_hora: datetime
    qntd_cafe: int = 0
    descricao: str = None

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.astimezone(
                pytz.timezone("America/Sao_Paulo")
            ).strftime("%d/%m/%Y %H:%M:%S")
        }

class SalaSchema(BaseModel):
    nome: str
    local: str

    class Config:
        from_attributes = True