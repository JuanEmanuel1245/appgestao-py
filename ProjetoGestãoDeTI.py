# models.py – Projeto de Gestão de TI

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, ForeignKey, DateTime, Enum, Boolean,
    Numeric, CheckConstraint, create_engine
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
import enum

# Base de metadados do SQLAlchemy
Base = declarative_base()

# ===========================================================
# ENUMS (para categorizar de forma controlada)
# ===========================================================

class CategoriaChamado(enum.Enum):
    SEM_INTERNET = "Sem Internet"
    VLAN = "VLAN"
    WIFI = "Wi-Fi"
    CABO_ROMPIDO = "Cabo Rompido"
    OUTROS = "Outros"

class StatusChamado(enum.Enum):
    ABERTO = "Aberto"
    EM_ATENDIMENTO = "Em Atendimento"
    FECHADO = "Fechado"

class Prioridade(enum.Enum):
    BAIXA = "Baixa"
    MEDIA = "Média"
    ALTA = "Alta"
    CRITICA = "Crítica"

class StatusIP(enum.Enum):
    ALOCADO = "Alocado"
    LIVRE = "Livre"

class TipoAtivo(enum.Enum):
    COMPUTADOR = "Computador"
    NOTEBOOK = "Notebook"
    SWITCH = "Switch"
    ROTEADOR = "Roteador"

# ===========================================================
# MODELOS
# ===========================================================

class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True)
    nome = Column(String(120), nullable=False)
    email = Column(String(120), nullable=False)
    telefone = Column(String(20), nullable=False)

    chamados = relationship("Chamado", back_populates="cliente", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Cliente id={self.id}, nome='{self.nome}', email='{self.email}'>"


class Chamado(Base):
    __tablename__ = "chamados"

    id = Column(Integer, primary_key=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    categoria = Column(Enum(CategoriaChamado), nullable=False)
    prioridade = Column(Enum(Prioridade), nullable=False)
    descricao = Column(String(255), nullable=False)
    status = Column(Enum(StatusChamado), nullable=False, default=StatusChamado.ABERTO)
    data_abertura = Column(DateTime, default=datetime.utcnow)
    data_fechamento = Column(DateTime, nullable=True)

    cliente = relationship("Cliente", back_populates="chamados")

    def __repr__(self):
        return (f"<Chamado id={self.id}, categoria={self.categoria.value}, "
                f"prioridade={self.prioridade.value}, status={self.status.value}>")


class IP(Base):
    __tablename__ = "ips"

    id = Column(Integer, primary_key=True)
    endereco_ip = Column(String(15), unique=True, nullable=False)
    mac_address = Column(String(17), unique=True, nullable=True)
    status = Column(Enum(StatusIP), nullable=False, default=StatusIP.LIVRE)
    reservado_para = Column(String(120), nullable=True)

    def __repr__(self):
        return f"<IP {self.endereco_ip} - {self.status.value}>"


class Ativo(Base):
    __tablename__ = "ativos"

    id = Column(Integer, primary_key=True)
    nome = Column(String(120), nullable=False)
    tipo = Column(Enum(TipoAtivo), nullable=False)
    ip_id = Column(Integer, ForeignKey("ips.id"), nullable=True)
    mac_address = Column(String(17), nullable=True)
    localizacao = Column(String(120), nullable=True)
    status_operacional = Column(String(50), default="Operacional")

    ip = relationship("IP")

    def __repr__(self):
        return f"<Ativo id={self.id}, nome='{self.nome}', tipo={self.tipo.value}, status='{self.status_operacional}'>"


# ===========================================================
# FUNÇÕES DE CONEXÃO E SESSÃO
# ===========================================================

def get_engine(db_url: str = "sqlite:///gestao_ti.db"):
    """Cria e retorna o engine do banco de dados"""
    return create_engine(db_url, echo=False, future=True)


def create_session(db_url: str = "sqlite:///gestao_ti.db"):
    """Cria e retorna uma sessão"""
    engine = get_engine(db_url)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    return SessionLocal