#Arquivo com as Rotas referenes ao sistema de Reserva de Salas
from fastapi import APIRouter, Depends, HTTPException
from models import Reunioes, Sala
from dependencies import pegar_sessao_db, verificar_token
from schemas import ReservaSchema
from sqlalchemy.orm import Session
from datetime import datetime, timezone

meetings_router = APIRouter(prefix="/meeting", tags=["Reservas"], dependencies=[Depends(verificar_token)])

@meetings_router.get("/listar_reserva/{reserva_id}", response_model=ReservaSchema)
async def listar_reserva(reserva_id: int, session: Session = Depends(pegar_sessao_db)):
    """
    Essa é a rota para listar uma reserva específica de sala. Todas as rotas de salas precisam de autenticação.
    """
    reserva = session.query(Reunioes).filter(Reunioes.id==reserva_id).first()
    if not reserva:
        raise HTTPException(status_code=404, detail="Reserva não encontrada!")
    

    return ReservaSchema(
        reuniao_id=reserva.id,
        sala_id=reserva.sala_id,
        sala_nome=reserva.sala_nome.nome,
        usuario_id=reserva.usuario_id,
        usuario_nome=reserva.usuario_nome.nome,
        data_hora=reserva.data_hora,
        qntd_cafe=reserva.qntd_cafe,
        descricao=reserva.descricao
    )

@meetings_router.get("/listar_reservas_data", response_model=list[ReservaSchema])
async def listar_reservas_data(data: datetime,  session: Session = Depends(pegar_sessao_db)):
    """
    Essa é a rota para listar as reservas de salas com base em uma data. Data no padrão americano (YYYY-MM-DD). Todas as rotas de salas precisam de autenticação.
    """
    data_inicio = datetime(data.year, data.month, data.day, 0, 0, 0, tzinfo=timezone.utc)
    data_fim = datetime(data.year, data.month, data.day, 23, 59, 59, tzinfo=timezone.utc)
    
    reservas = (session.query(Reunioes).filter(Reunioes.data_hora >= data_inicio, Reunioes.data_hora <= data_fim).all())

    resultado = []
    for r in reservas:
        resultado.append(
            ReservaSchema(
                reuniao_id=r.id,
                sala_id=r.sala_id,
                sala_nome=r.sala_nome.nome,
                usuario_id=r.usuario_id,
                usuario_nome=r.usuario_nome.nome,
                data_hora=r.data_hora,
                qntd_cafe=r.qntd_cafe,
                descricao=r.descricao,
            )
        )

    return resultado

@meetings_router.get("/listar_reservas_sala/{sala_id}", response_model=list[ReservaSchema])
async def listar_reservas_sala(sala_id: int, session: Session = Depends(pegar_sessao_db)):
    """
    Essa é a rota para listar as reservas de uma sala específica. Todas as rotas de salas precisam de autenticação.
    """
    reservas = session.query(Reunioes).filter(Reunioes.sala_id==sala_id).all()
    
    resultado = []
    for r in reservas:
        resultado.append(
            ReservaSchema(
                reuniao_id=r.id,
                sala_id=r.sala_id,
                sala_nome=r.sala_nome.nome,
                usuario_id=r.usuario_id,
                usuario_nome=r.usuario_nome.nome,
                data_hora=r.data_hora,
                qntd_cafe=r.qntd_cafe,
                descricao=r.descricao,
            )
        )

    return resultado

@meetings_router.get("/listar_reservas_usuario/{usuario_id}", response_model=list[ReservaSchema])
async def listar_reservas_usuario(usuario_id: int, session: Session = Depends(pegar_sessao_db)):
    """
    Essa é a rota para listar as reservas de um usuário específico. Todas as rotas de salas precisam de autenticação.
    """
    reservas = session.query(Reunioes).filter(Reunioes.usuario_id==usuario_id).all()
    
    resultado = []
    for r in reservas:
        resultado.append(
            ReservaSchema(
                reuniao_id=r.id,
                sala_id=r.sala_id,
                sala_nome=r.sala_nome.nome,
                usuario_id=r.usuario_id,
                usuario_nome=r.usuario_nome.nome,
                data_hora=r.data_hora,
                qntd_cafe=r.qntd_cafe,
                descricao=r.descricao,
            )
        )

    return resultado

@meetings_router.post("/criar_reserva")
async def criar_reserva(reserva_schema: ReservaSchema, session: Session = Depends(pegar_sessao_db), usuario = Depends(verificar_token)):
    """
    Essa é a rota para reservar uma sala. As reservas são sempre criadas com o usuário que esta logado como responsável. Todas as rotas de salas precisam de autenticação.
    """
    reserva = session.query(Reunioes).filter(Reunioes.sala_id==reserva_schema.sala_id, Reunioes.data_hora==reserva_schema.data_hora).first()
    if reserva:
        raise HTTPException(status_code=400, detail="Esta sala já está reservada para este horário!")
    else:
        sala = session.query(Sala).filter(Sala.id==reserva_schema.sala_id).first()
        if not sala:
            raise HTTPException(status_code=404, detail="Sala não encontrada!")
        else:
            nova_reserva = Reunioes(sala_id=reserva_schema.sala_id, usuario_id=usuario.id, data_hora=reserva_schema.data_hora, qntd_cafe=reserva_schema.qntd_cafe, descricao=reserva_schema.descricao)
            session.add(nova_reserva)
            session.commit()
            return {"message": "Reserva da sala realizada com sucesso!"}
    
@meetings_router.post("/editar_reserva")
async def editar_reserva(reserva_id: int, reserva_schema: ReservaSchema, session: Session = Depends(pegar_sessao_db), usuario = Depends(verificar_token)):
    """
    Essa é a rota para editar uma reserva de sala. A reserva só pode ser editada pelo dono da reserva ou por um Administrador do sistema. Alterações de Responsável pela Reserva não são permitidas. Todas as rotas de salas precisam de autenticação.
    """
    reserva = session.query(Reunioes).filter(Reunioes.id==reserva_id).first()
    if not reserva:
        raise HTTPException(status_code=404, detail="Reserva não encontrada!")
    else:
        if reserva.usuario_id != usuario.id and not usuario.admin:
            raise HTTPException(status_code=403, detail="Você não tem permissão para editar esta reserva!")
        else:
            sala = session.query(Sala).filter(Sala.id==reserva_schema.sala_id).first()
            if not sala:
                raise HTTPException(status_code=404, detail="Sala não encontrada!")
            else:
                conflito_reserva = session.query(Reunioes).filter(Reunioes.sala_id==reserva_schema.sala_id, Reunioes.data_hora==reserva_schema.data_hora, Reunioes.id!=reserva_id).first()
                if conflito_reserva:
                    raise HTTPException(status_code=400, detail="Esta sala já está reservada para este horário!")
                else:
                    reserva.sala_id = reserva_schema.sala_id
                    reserva.data_hora = reserva_schema.data_hora
                    reserva.qntd_cafe = reserva_schema.qntd_cafe
                    reserva.descricao = reserva_schema.descricao
                    session.commit()
                    return {"message": "Reserva editada com sucesso!"}
    
@meetings_router.post("/cancelar_reserva/{reserva_id}")
async def cancelar_reserva(reserva_id: int, session: Session = Depends(pegar_sessao_db), usuario = Depends(verificar_token)):
    """
    Essa é a rota para cancelar uma reserva de sala. A reserva só pode ser cancelada pelo dono da reserva ou por um usuário com papel de Admin do sistema. Todas as rotas de salas precisam de autenticação.
    """
    reserva = session.query(Reunioes).filter(Reunioes.id==reserva_id).first()
    if not reserva:
        raise HTTPException(status_code=404, detail="Reserva não encontrada!")
    else:
        if reserva.usuario_id != usuario.id and not usuario.admin:
            raise HTTPException(status_code=403, detail="Você não tem permissão para cancelar esta reserva!")
        else:
            session.delete(reserva)
            session.commit()
            return {"message": f"Reserva da sala {reserva.sala_id} na data {reserva.data_hora} cancelada com sucesso!"}