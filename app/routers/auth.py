from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(
    prefix="/auth",
    tags=["Autenticação"]
)


@router.post("/register", response_model=schemas.Usuario, status_code=status.HTTP_201_CREATED)
def register(user: schemas.UsuarioCreate, db: Session = Depends(get_db)):


    db_user = db.query(models.Usuario).filter(
        models.Usuario.username == user.username
    ).first()
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username já fpoi registrado"
        )
    

    db_user = db.query(models.Usuario).filter(
        models.Usuario.email == user.email
    ).first()
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email já foi registrado"
        )
    

    hashed_password = auth.get_password_hash(user.password)
    

    db_user = models.Usuario(
        username=user.username,
        email=user.email,
        password_hash=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user


@router.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):

    user = db.query(models.Usuario).filter(
        models.Usuario.username == form_data.username
    ).first()
    

    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="usuario ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = auth.create_access_token(data={"sub": user.username})
    
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.Usuario)
def read_current_user(current_user: models.Usuario = Depends(auth.get_current_user)):

    return current_user
