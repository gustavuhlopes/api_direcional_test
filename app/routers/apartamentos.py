from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas
from ..database import get_db
from ..auth import get_current_user

router = APIRouter(
    prefix="/apartamentos",
    tags=["Apartamentos"]
)


@router.post("/", response_model=schemas.Apartamento, status_code=status.HTTP_201_CREATED)
def create_apartamento(
    apartamento: schemas.ApartamentoCreate,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user)
):
    db_apartamento = db.query(models.Apartamento).filter(
        models.Apartamento.numero == apartamento.numero
    ).first()
    if db_apartamento:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Número do apartamento já cadastrado"
        )
    db_apartamento = models.Apartamento(**apartamento.dict())
    db.add(db_apartamento)
    db.commit()
    db.refresh(db_apartamento)
    return db_apartamento


@router.get("/", response_model=List[schemas.Apartamento])
def read_apartamentos(
    skip: int = 0,
    limit: int = 100,
    status_filter: str = None,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user)
):
    query = db.query(models.Apartamento)
    if status_filter:
        query = query.filter(models.Apartamento.status == status_filter)
    apartamentos = query.offset(skip).limit(limit).all()
    return apartamentos


@router.get("/{apartamento_id}", response_model=schemas.Apartamento)
def read_apartamento(
    apartamento_id: int,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user)
):
    apartamento = db.query(models.Apartamento).filter(
        models.Apartamento.id == apartamento_id
    ).first()
    if not apartamento:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Apartamento não encontrado"
        )
    return apartamento


@router.put("/{apartamento_id}", response_model=schemas.Apartamento)
def update_apartamento(
    apartamento_id: int,
    apartamento_update: schemas.ApartamentoUpdate,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user)
):
    db_apartamento = db.query(models.Apartamento).filter(
        models.Apartamento.id == apartamento_id
    ).first()
    if not db_apartamento:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Apartamento não encontrado"
        )
    update_data = apartamento_update.dict(exclude_unset=True)
    if "numero" in update_data:
        existing = db.query(models.Apartamento).filter(
            models.Apartamento.numero == update_data["numero"],
            models.Apartamento.id != apartamento_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Número do apartamento já cadastrado"
            )
    for key, value in update_data.items():
        setattr(db_apartamento, key, value)
    db.commit()
    db.refresh(db_apartamento)
    return db_apartamento


@router.delete("/{apartamento_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_apartamento(
    apartamento_id: int,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user)
):
    db_apartamento = db.query(models.Apartamento).filter(
        models.Apartamento.id == apartamento_id
    ).first()
    if not db_apartamento:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Apartamento não encontrado"
        )
    db.delete(db_apartamento)
    db.commit()
    return None
