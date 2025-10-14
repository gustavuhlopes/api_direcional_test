from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from .database import Base
import enum
from datetime import datetime



class StatusApartamento(str, enum.Enum):
    disponivel = "disponivel"
    reservado = "reservado"
    vendido = "vendido"


class StatusReserva(str, enum.Enum):
    ativa = "ativa"
    cancelada = "cancelada"
    confirmada = "confirmada"


class Usuario(Base):
    __tablename__ = "usuarios"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    data_criacao = Column(DateTime, default=datetime.utcnow)

class Cliente(Base):
    __tablename__ = "clientes"
    
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    cpf = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    telefone = Column(String)
    data_cadastro = Column(DateTime, default=datetime.utcnow)
    
    reservas = relationship("Reserva", back_populates="cliente")
    vendas = relationship("Venda", back_populates="cliente")



class Apartamento(Base):
    __tablename__ = "apartamentos"
    
    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String, unique=True, index=True, nullable=False)
    andar = Column(Integer, nullable=False)
    quartos = Column(Integer, nullable=False)
    metragem = Column(Float, nullable=False)
    preco = Column(Float, nullable=False)
    status = Column(Enum(StatusApartamento), default=StatusApartamento.disponivel)
    data_cadastro = Column(DateTime, default=datetime.utcnow)
    
    reservas = relationship("Reserva", back_populates="apartamento")
    vendas = relationship("Venda", back_populates="apartamento")


class Reserva(Base):
    __tablename__ = "reservas"
    
    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    apartamento_id = Column(Integer, ForeignKey("apartamentos.id"), nullable=False)
    data_reserva = Column(DateTime, default=datetime.utcnow)
    status = Column(Enum(StatusReserva), default=StatusReserva.ativa)

    cliente = relationship("Cliente", back_populates="reservas")
    apartamento = relationship("Apartamento", back_populates="reservas")


class Venda(Base):
    __tablename__ = "vendas"
    
    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    apartamento_id = Column(Integer, ForeignKey("apartamentos.id"), nullable=False)
    data_venda = Column(DateTime, default=datetime.utcnow)
    valor_venda = Column(Float, nullable=False)
    forma_pagamento = Column(String)
    
    cliente = relationship("Cliente", back_populates="vendas")
    apartamento = relationship("Apartamento", back_populates="vendas")
