from fastapi import Depends, HTTPException
from main import SECRET_KEY, ALGORITHM, oauth2_scheme
from models import db, Usuario
from sqlalchemy.orm import sessionmaker, Session
from jose import jwt, JWTError

def pegar_sessao_db():
    """
    Dependência para obter uma sessão de banco de dados.
    """
    try:    
        Session = sessionmaker(bind=db)
        session = Session()
        yield session
    finally:
        session.close()

def verificar_token(token: str = Depends(oauth2_scheme), sessao: Session = Depends(pegar_sessao_db)):
    """
    Função para verificar token de autenticação do usuário
    """
    try:
        dic_info = jwt.decode(token, SECRET_KEY, ALGORITHM)
        id_usuario = int(dic_info.get("sub"))
        usuario = sessao.query(Usuario).filter(Usuario.id==id_usuario).first()
        if not usuario:
            raise HTTPException(status_code=401, detail="Acesso Inválido!")
        return usuario
    except JWTError:
        raise HTTPException(status_code=401, detail="Acesso Negado!")
