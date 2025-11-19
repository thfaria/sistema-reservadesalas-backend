#Arquivo com as Rotas de Autenticação do sistema
from fastapi import APIRouter, Depends, HTTPException
from models import Usuario
from dependencies import pegar_sessao_db, verificar_token
from main import bcrypt_context, SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
from schemas import UsuarioSchema, LoginSchema
from sqlalchemy.orm import Session
from jose import jwt
from datetime import datetime, timedelta, timezone
from fastapi.security import OAuth2PasswordRequestForm

auth_router = APIRouter(prefix="/auth", tags=["Autenticação"])

def criar_token(id_usuario: int):
    """
    Função para criar token de autenticação do usuário
    """
    data_expiracao = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    dic_info = { "sub": str(id_usuario), "exp": data_expiracao }

    jwt_codificado = jwt.encode(dic_info, SECRET_KEY, ALGORITHM)
    return jwt_codificado

@auth_router.post("/criar_conta")
async def criar_conta(usuario_schema: UsuarioSchema, session: Session = Depends(pegar_sessao_db)):
    """
    Essa é a rota para criação de conta de usuário no sistema. Usuários criados por essa rota são sempre ativos e não administradores.
    """
    usuario = session.query(Usuario).filter(Usuario.email==usuario_schema.email).first()
    if usuario:
        raise HTTPException(status_code=400, detail="E-mail já utilizado!")
    else:
        senha_criptografada = bcrypt_context.hash(usuario_schema.senha)
        novo_usuario = Usuario(nome=usuario_schema.nome, email=usuario_schema.email, senha=senha_criptografada, ativo=True, admin=False)
        session.add(novo_usuario)
        session.commit()
        return {"message": "Usuário criado com sucesso!"}
    
@auth_router.post("/criar_conta_admin")
async def criar_conta_admin(usuario_schema: UsuarioSchema, session: Session = Depends(pegar_sessao_db), usuario = Depends(verificar_token)):
    """
    Essa é a rota para criação de conta de administradores. Apenas Administradores podem criar outros Administradores.
    """
    if not usuario.admin:
        raise HTTPException(status_code=403, detail="Apenas administradores podem criar outros administradores!")
    else:
        usuario = session.query(Usuario).filter(Usuario.email==usuario_schema.email).first()
        if usuario:
            raise HTTPException(status_code=400, detail="E-mail já utilizado!")
        else:
            senha_criptografada = bcrypt_context.hash(usuario_schema.senha)
            novo_usuario = Usuario(nome=usuario_schema.nome, email=usuario_schema.email, senha=senha_criptografada, ativo=usuario_schema.ativo, admin=usuario_schema.admin)
            session.add(novo_usuario)
            session.commit()
            return {"message": "Usuário criado com sucesso!"}

@auth_router.post("/listar_contas")
async def listar_contas(session: Session = Depends(pegar_sessao_db), usuario = Depends(verificar_token)):
    """
    Essa é a rota para listar todos os usuários do sistema.
    """
    usuarios = session.query(Usuario).all()
    return usuarios
    
@auth_router.post("/editar_contas")
async def editar_contas(usuario_id: int, usuario_schema: UsuarioSchema, session: Session = Depends(pegar_sessao_db), usuario = Depends(verificar_token)):
    """
    Essa é a rota para editar usuários do sistema. Apenas Administradores podem editar outros usuários.
    """
    if not usuario.admin:
        raise HTTPException(status_code=403, detail="Apenas administradores podem editar os usuários!")
    else:
        usuario_editar = session.query(Usuario).filter(Usuario.id==usuario_id).first()
        if not usuario_editar:
            raise HTTPException(status_code=404, detail="Usuário não encontrado!")
        else:
            usuario_editar.nome = usuario_schema.nome
            usuario_editar.email =  usuario_schema.email
            if usuario_schema.senha:
                usuario_editar.senha = bcrypt_context.hash(usuario_schema.senha)
            usuario_editar.ativo = usuario_schema.ativo
            usuario_editar.admin = usuario_schema.admin
            session.commit()
            return {"message": "Usuário editado com sucesso!"}
        
@auth_router.post("/trocar_senha")
async def trocar_senha(senha_atual: str, nova_senha: str, session: Session = Depends(pegar_sessao_db), usuario = Depends(verificar_token)):
    """
    Essa é a rota para troca de senha do usuário logado no sistema.
    """
    senha_valida = bcrypt_context.verify(senha_atual, usuario.senha)
    if not senha_valida:
        raise HTTPException(status_code=400, detail="Senha atual incorreta!")
    else:
        usuario.senha = bcrypt_context.hash(nova_senha)
        session.commit()
        return {"message": "Senha alterada com sucesso!"}
    
@auth_router.post("/login")
async def login(login_schema: LoginSchema, session: Session = Depends(pegar_sessao_db)):
    """
    Essa é a rota para login de usuário no sistema
    """
    usuario = session.query(Usuario).filter(Usuario.email==login_schema.email).first()
    if not usuario:
        raise HTTPException(status_code=400, detail="Usuário não encontrado!")
    else:
        senha_valida = bcrypt_context.verify(login_schema.senha, usuario.senha)
        if not senha_valida:
            raise HTTPException(status_code=400, detail="Senha inválida!")
        else:
            access_token = criar_token(usuario.id)
            return {
                "access_token": access_token, 
                "token_type": "bearer"
                }
        

@auth_router.post("/login_form")
async def login_form(dados_formulario: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(pegar_sessao_db)):
    """
    Essa é a rota para login de usuário no sistema a partir do formulário presente na tela de Docs do FastAPI
    """
    usuario = session.query(Usuario).filter(Usuario.email==dados_formulario.username).first()
    if not usuario:
        raise HTTPException(status_code=400, detail="Usuário não encontrado!")
    else:
        senha_valida = bcrypt_context.verify(dados_formulario.password, usuario.senha)
        if not senha_valida:
            raise HTTPException(status_code=400, detail="Senha inválida!")
        else:
            access_token = criar_token(usuario.id)
            return {
                "access_token": access_token, 
                "token_type": "bearer"
                }
        

@auth_router.get("/validar_token")
async def validar_token(usuario: Usuario = Depends(verificar_token)):
    """
    Essa é a rota para validação do token de autenticação do usuário
    """
    if not usuario:
        raise HTTPException(status_code=401, detail="Token inválido ou expirado!")
    else:
        return {"message": "Token válido!", "usuario": usuario.nome, "email": usuario.email}