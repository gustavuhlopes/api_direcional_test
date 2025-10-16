from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


# USUARIO 

class UsuarioBase(BaseModel):
    username: str
    email: EmailStr


class UsuarioCreate(UsuarioBase):
    password: str = Field(..., min_length=8, max_length=72)


class Usuario(UsuarioBase):
    id: int
    data_criacao: datetime
    
    class Config:
        from_attributes = True


# CLIENTE

class ClienteBase(BaseModel):
    nome: str = Field(..., min_length=3, max_length=255)
    cpf: str = Field(..., min_length=11, max_length=11)
    email: EmailStr
    telefone: Optional[str] = None


class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=3, max_length=255)
    cpf: Optional[str] = Field(None, min_length=11, max_length=11)
    email: Optional[EmailStr] = None
    telefone: Optional[str] = None


class Cliente(ClienteBase):
    id: int
    data_cadastro: datetime
    
    class Config:
        from_attributes = True


# APARTAMENTO

class ApartamentoBase(BaseModel):
    numero: str
    andar: int
    quartos: int
    metragem: float
    preco: float


class ApartamentoCreate(ApartamentoBase):
    pass


class ApartamentoUpdate(BaseModel):
    numero: Optional[str] = None
    andar: Optional[int] = None
    quartos: Optional[int] = None
    metragem: Optional[float] = None
    preco: Optional[float] = None


class Apartamento(ApartamentoBase):
    id: int
    status: str
    data_cadastro: datetime
    
    class Config:
        from_attributes = True


# RESERVA 

class ReservaBase(BaseModel):
    cliente_id: int
    apartamento_id: int


class ReservaCreate(ReservaBase):
    pass


class Reserva(ReservaBase):
    id: int
    data_reserva: datetime
    status: str
    
    class Config:
        from_attributes = True


# VENDA

class VendaBase(BaseModel):
    cliente_id: int
    apartamento_id: int
    valor_venda: float
    forma_pagamento: Optional[str] = None


class VendaCreate(VendaBase):
    pass


class Venda(VendaBase):
    id: int
    data_venda: datetime
    
    class Config:
        from_attributes = True


# AUTENTICACAO

class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None
