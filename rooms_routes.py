#Arquivo com as Rotas referenes ao sistema de Reserva de Salas
from fastapi import APIRouter, Depends, HTTPException
from models import Sala
from dependencies import pegar_sessao_db, verificar_token
from schemas import SalaSchema
from sqlalchemy.orm import Session

rooms_router = APIRouter(prefix="/rooms", tags=["Salas"], dependencies=[Depends(verificar_token)])

@rooms_router.get("/listar_salas")
async def listar_salas(session: Session = Depends(pegar_sessao_db)):
    """
    Essa é a rota para listar as salas disponíveis. Todas as rotas de salas precisam de autenticação.
    """
    salas = session.query(Sala).all()
    return salas    

@rooms_router.post("/criar_sala")
async def criar_sala(sala_schema: SalaSchema, session: Session = Depends(pegar_sessao_db), usuario = Depends(verificar_token)):
    """
    Essa é a rota para criar uma sala. Esse processo só pode ser executado por administradores do sistema. Todas as rotas de salas precisam de autenticação.
    """
    if not usuario.admin:
        raise HTTPException(status_code=403, detail="Apenas administradores podem criar salas!")
    else:
        sala = session.query(Sala).filter(Sala.nome==sala_schema.nome).first()
        if sala:
            raise HTTPException(status_code=400, detail="Já existe uma sala com este nome!")
        else:
            nova_sala = Sala(nome=sala_schema.nome, local=sala_schema.local)
            session.add(nova_sala)
            session.commit()
            return {"message": "Sala criada com sucesso!"}
        
@rooms_router.post("/editar_sala")
#async def editar_sala(sala_id: int, sala_schema: SalaSchema, session: Session = Depends(pegar_sessao_db), usuario = Depends(verificar_token)):
async def editar_sala(payload: dict, session: Session = Depends(pegar_sessao_db), usuario = Depends(verificar_token)):
    """
    Essa é a rota para editar salas. Esse processo só pode ser executado por administradores do sistema. Todas as rotas de salas precisam de autenticação.
    """
    if not usuario.admin:
        raise HTTPException(status_code=403, detail="Apenas administradores podem editar salas!")
    else:
        sala_id = int(payload["sala_id"])
        sala_schema = SalaSchema(**payload["sala_schema"])


        sala = session.query(Sala).filter(Sala.id==sala_id).first()
        if not sala:
            raise HTTPException(status_code=404, detail="Sala não encontrada!")
        else:
            sala.nome = sala_schema.nome
            sala.local = sala_schema.local
            session.commit()
            return {"message": "Sala editada com sucesso!"}