
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas
from ..database import get_db
from ..auth import get_current_user

router = APIRouter(
    prefix="/reservas",
    tags=["Reservas"]
)


@router.post("/", response_model=schemas.Reserva, status_code=status.HTTP_201_CREATED)
def create_reserva(
    reserva: schemas.ReservaCreate,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user)
):
    cliente = db.query(models.Cliente).filter(
        models.Cliente.id == reserva.cliente_id
    ).first()
    if not cliente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente não encontrado"
        )
    apartamento = db.query(models.Apartamento).filter(
        models.Apartamento.id == reserva.apartamento_id
    ).first()
    if not apartamento:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Apartamento não encontrado"
        )
    if apartamento.status != models.StatusApartamento.disponivel:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Apartamento não está disponível (status: {apartamento.status})"
        )
    db_reserva = models.Reserva(**reserva.dict())
    db.add(db_reserva)
    apartamento.status = models.StatusApartamento.reservado
    db.commit()
    db.refresh(db_reserva)
    return db_reserva


@router.get("/", response_model=List[schemas.Reserva])
def read_reservas(
    skip: int = 0,
    limit: int = 100,
    status_filter: str = None,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user)
):
    query = db.query(models.Reserva)
    if status_filter:
        query = query.filter(models.Reserva.status == status_filter)
    reservas = query.offset(skip).limit(limit).all()
    return reservas


@router.get("/{reserva_id}", response_model=schemas.Reserva)
def read_reserva(
    reserva_id: int,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user)
):
    reserva = db.query(models.Reserva).filter(
        models.Reserva.id == reserva_id
    ).first()
    if not reserva:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reserva não encontrada"
        )
    return reserva


@router.delete("/{reserva_id}", status_code=status.HTTP_204_NO_CONTENT)
def cancel_reserva(
    reserva_id: int,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user)
):
    db_reserva = db.query(models.Reserva).filter(
        models.Reserva.id == reserva_id
    ).first()
    if not db_reserva:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reserva não encontrada"
        )
    db_reserva.status = models.StatusReserva.cancelada
    apartamento = db.query(models.Apartamento).filter(
        models.Apartamento.id == db_reserva.apartamento_id
    ).first()
    if apartamento:
        apartamento.status = models.StatusApartamento.disponivel
    db.commit()
    return None
