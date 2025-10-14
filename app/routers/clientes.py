from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(
    prefix="/clientes",
    tags=["Clientes"],
    dependencies=[Depends(auth.get_current_user)]
)

# cria cliente
@router.post("/", response_model=schemas.Cliente, status_code=status.HTTP_201_CREATED)
def create_cliente(cliente: schemas.ClienteCreate, db: Session = Depends(get_db)):

    db_cliente = db.query(models.Cliente).filter(
        models.Cliente.cpf == cliente.cpf
    ).first()
    if db_cliente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="CPF já existe"
        )
    
    db_cliente = db.query(models.Cliente).filter(
        models.Cliente.email == cliente.email
    ).first()
    if db_cliente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email já existe"
        )
    

    db_cliente = models.Cliente(**cliente.dict())
    db.add(db_cliente)
    db.commit()
    db.refresh(db_cliente)
    
    return db_cliente


# retorna clientes
@router.get("/", response_model=List[schemas.Cliente])
def read_clientes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):

    clientes = db.query(models.Cliente).offset(skip).limit(limit).all()
    return clientes

# retorna cliente pelo id
@router.get("/{cliente_id}", response_model=schemas.Cliente)
def read_cliente(cliente_id: int, db: Session = Depends(get_db)):

    cliente = db.query(models.Cliente).filter(models.Cliente.id == cliente_id).first()
    if not cliente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente não encontrado"
        )
    return cliente

# atualiza cliente
@router.put("/{cliente_id}", response_model=schemas.Cliente)
def update_cliente(
    cliente_id: int,
    cliente_update: schemas.ClienteUpdate,
    db: Session = Depends(get_db)
):
    db_cliente = db.query(models.Cliente).filter(models.Cliente.id == cliente_id).first()
    if not db_cliente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente não encontrado"
        )
    
    update_data = cliente_update.dict(exclude_unset=True)
    
    if "cpf" in update_data:
        existing = db.query(models.Cliente).filter(
            models.Cliente.cpf == update_data["cpf"],
            models.Cliente.id != cliente_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="CPF já existe"
            )
    
    if "email" in update_data:
        existing = db.query(models.Cliente).filter(
            models.Cliente.email == update_data["email"],
            models.Cliente.id != cliente_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email já existe"
            )
    
    for key, value in update_data.items():
        setattr(db_cliente, key, value)
    
    db.commit()
    db.refresh(db_cliente)
    
    return db_cliente

#  deleta cliente
@router.delete("/{cliente_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cliente(cliente_id: int, db: Session = Depends(get_db)):
    db_cliente = db.query(models.Cliente).filter(models.Cliente.id == cliente_id).first()
    if not db_cliente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente não encontrado"
        )
    
    db.delete(db_cliente)
    db.commit()
    
    return None
