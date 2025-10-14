from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import engine, Base
from .routers import auth, clientes, apartamentos, reservas, vendas


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Direcional - Gestão de Vendas",
    description="API para gerenciamento de clientes, apartamentos, reservas e vendas",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth.router)
app.include_router(clientes.router)
app.include_router(apartamentos.router)
app.include_router(reservas.router)
app.include_router(vendas.router)


@app.get("/")
def root():

    return {
        "message": "API Direcional - Gestão de Vendas",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
def health_check():

    return {"status": "healthy"}
