#Arquivo com os modelos do banco de dados
from sqlalchemy import create_engine, Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import declarative_base, relationship

# Conexção do banco de dados
db = create_engine("sqlite:///banco.db")

# Base do banco de dados
Base = declarative_base()

# Classes e tabelas do banco de dados
# Usuarios
class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String, nullable=False)
    email = Column("email", String, unique=True, nullable=False)
    senha = Column("senha", String, nullable=False)
    ativo = Column("ativo", Boolean, default=True)
    admin = Column("admin", Boolean, default=False)

    def __init__(self, nome: str, email: str, senha: str, ativo: bool = True, admin: bool = False):
        self.nome = nome
        self.email = email
        self.senha = senha
        self.ativo = ativo
        self.admin = admin

# Salas
class Sala(Base):
    __tablename__ = "salas"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String, unique=True, nullable=False)
    local = Column("local", String, nullable=False)

    def __init__(self, nome: str, local: str):
        self.nome = nome
        self.local = local

# Reuniões
class Reunioes(Base):
    __tablename__ = "reunioes"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    sala_id = Column("sala_id", Integer, ForeignKey("salas.id"), nullable=False)
    sala_nome = relationship("Sala")
    usuario_id = Column("usuario_id", Integer, ForeignKey("usuarios.id"), nullable=False)
    usuario_nome = relationship("Usuario")
    data_hora = Column("data_hora", DateTime, nullable=False)
    qntd_cafe = Column("qntd_cafe", Integer, default=0)
    descricao = Column("descricao", String, nullable=True)

    def __init__(self, sala_id: int, usuario_id: int, data_hora: DateTime, qntd_cafe: int = 0, descricao: str = None):
        self.sala_id = sala_id
        self.usuario_id = usuario_id
        self.data_hora = data_hora
        self.qntd_cafe = qntd_cafe
        self.descricao = descricao
    
    
# Para criar uma migração no banco de dados: alembic revision --autogenerate -m "mensagem"
# Para aplicar a migração no banco de dados: alembic upgrade head