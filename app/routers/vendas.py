from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas
from ..database import get_db
from ..auth import get_current_user

router = APIRouter(
    prefix="/vendas",
    tags=["Vendas"]
)


@router.post("/", response_model=schemas.Venda, status_code=status.HTTP_201_CREATED)
def create_venda(
    venda: schemas.VendaCreate,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user)
):
    
    cliente = db.query(models.Cliente).filter(
        models.Cliente.id == venda.cliente_id
    ).first()
    if not cliente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente não encontrado"
        )
    
    apartamento = db.query(models.Apartamento).filter(
        models.Apartamento.id == venda.apartamento_id
    ).first()
    if not apartamento:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Apartamento não encontrado"
        )
    
    if apartamento.status == models.StatusApartamento.vendido:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Apartamento já foi vendido"
        )
    

    db_venda = models.Venda(**venda.dict())
    db.add(db_venda)
    
    
    apartamento.status = models.StatusApartamento.vendido
    
    reserva_ativa = db.query(models.Reserva).filter(
        models.Reserva.apartamento_id == venda.apartamento_id,
        models.Reserva.cliente_id == venda.cliente_id,
        models.Reserva.status == models.StatusReserva.ativa
    ).first()
    
    if reserva_ativa:
        reserva_ativa.status = models.StatusReserva.confirmada
    
    db.commit()
    db.refresh(db_venda)
    
    return db_venda


@router.get("/", response_model=List[schemas.Venda])
def read_vendas(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user)
):
  
    vendas = db.query(models.Venda).offset(skip).limit(limit).all()
    return vendas


@router.get("/{venda_id}", response_model=schemas.Venda)
def read_venda(
    venda_id: int,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user)
):
    
    venda = db.query(models.Venda).filter(models.Venda.id == venda_id).first()
    if not venda:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venda não encontrada"
        )
    return venda


@router.delete("/{venda_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_venda(
    venda_id: int,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user)
):

    db_venda = db.query(models.Venda).filter(models.Venda.id == venda_id).first()
    if not db_venda:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venda não encontrada"
        )
    
    apartamento = db.query(models.Apartamento).filter(
        models.Apartamento.id == db_venda.apartamento_id
    ).first()
    if apartamento:
        apartamento.status = models.StatusApartamento.disponivel
    

    db.delete(db_venda)
    db.commit()
    
    return None
