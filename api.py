from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime, date
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from typing import Optional

from modelo import Base, Viajante, Viagem, Marcacao, Restricao

app = FastAPI()

engine = create_engine('sqlite:///chronotravel.db')
Base.metadata.create_all(engine)

class ViagemCreate(BaseModel):
    origem_temporal: date
    destino_temporal: date
    destino_espacial: str
    duracao_estadia: int
    max_viajantes: int
    idade_min: int | None = None
    idade_max: int | None = None
    proibido_eventos_historicos: bool = False
    requisitos_fisicos_psicologicos: str


class ViajanteCreate(BaseModel):
    nome: str
    email: str
    data_nascimento: date


class MarcacaoCreate(BaseModel):
    viajante_id: int
    viagem_id: int


class ViagemPatch(BaseModel):
    idade_min: Optional[int] = None
    idade_max: Optional[int] = None
    proibido_eventos_historicos: Optional[bool] = None
    requisitos_fisicos_psicologicos: Optional[str] = None
    
# funçoes

def calcular_idade(data_nascimento):
    today = date.today()
    return today.year - data_nascimento.year - (
        (today.month, today.day) < (data_nascimento.month, data_nascimento.day)
    )


# viagens

@app.get("/viagens")
def listar_viagens():
    with Session(engine) as session:
        viagens = session.query(Viagem).all()

        return [
            {
                "id": v.id,
                "origem_temporal": v.origem_temporal,
                "destino_temporal": v.destino_temporal,
                "destino_espacial": v.destino_espacial,
                "duracao_estadia": v.duracao_estadia,
                "max_viajantes": v.max_viajantes,
                "restricao": {
                    "idade_min": v.restricao.idade_min if v.restricao else None,
                    "idade_max": v.restricao.idade_max if v.restricao else None,
                    "proibido_eventos_historicos": v.restricao.proibido_eventos_historicos if v.restricao else False,
                    "requisitos": v.restricao.requisitos_fisicos_psicologicos if v.restricao else ""
                }
            }
            for v in viagens
        ]


@app.get("/viagens/{id}")
def ver_viagem(id: int):
    with Session(engine) as session:
        viagem = session.get(Viagem, id)

        if not viagem:
            raise HTTPException(status_code=404, detail="Viagem não encontrada")

        return {
            "id": viagem.id,
            "origem_temporal": viagem.origem_temporal,
            "destino_temporal": viagem.destino_temporal,
            "destino_espacial": viagem.destino_espacial,
            "duracao_estadia": viagem.duracao_estadia,
            "max_viajantes": viagem.max_viajantes,
            "restricao": {
                "idade_min": viagem.restricao.idade_min if viagem.restricao else None,
                "idade_max": viagem.restricao.idade_max if viagem.restricao else None,
                "proibido_eventos_historicos": viagem.restricao.proibido_eventos_historicos if viagem.restricao else False,
                "requisitos": viagem.restricao.requisitos_fisicos_psicologicos if viagem.restricao else ""
            }
        }


@app.post("/viagens")
def criar_viagem(data: ViagemCreate):
    with Session(engine) as session:
        viagem = Viagem(
            origem_temporal=data.origem_temporal,
            destino_temporal=data.destino_temporal,
            destino_espacial=data.destino_espacial,
            duracao_estadia=data.duracao_estadia,
            max_viajantes=data.max_viajantes
        )

        session.add(viagem)
        session.commit()
        session.refresh(viagem)

        restricao = Restricao(
            viagem_id=viagem.id,
            idade_min=data.idade_min,
            idade_max=data.idade_max,
            proibido_eventos_historicos=data.proibido_eventos_historicos,
            requisitos_fisicos_psicologicos=data.requisitos_fisicos_psicologicos
        )

        session.add(restricao)
        session.commit()

        return {"message": "Viagem criada", "id": viagem.id}


@app.patch("/viagens/{id}")
def patch_viagem(id: int, data: ViagemPatch):
    with Session(engine) as session:
        viagem = session.get(Viagem, id)
        if not viagem:
            raise HTTPException(status_code=404, detail="Viagem não encontrada")

        if viagem.restricao:
            if data.idade_min is not None:
                viagem.restricao.idade_min = data.idade_min
            if data.idade_max is not None:
                viagem.restricao.idade_max = data.idade_max
            if data.proibido_eventos_historicos is not None:
                viagem.restricao.proibido_eventos_historicos = data.proibido_eventos_historicos
            if data.requisitos_fisicos_psicologicos is not None:
                viagem.restricao.requisitos_fisicos_psicologicos = data.requisitos_fisicos_psicologicos

        session.commit()
        return {"message": "Viagem atualizada"}


@app.delete("/viagens/{id}")
def apagar_viagem(id: int):
    with Session(engine) as session:
        viagem = session.get(Viagem, id)

        if not viagem:
            raise HTTPException(status_code=404, detail="Viagem não encontrada")

        session.delete(viagem)
        session.commit()

        return {"message": "Viagem apagada"}


# viajantes

@app.get("/viajantes")
def listar_viajantes():
    with Session(engine) as session:
        viajantes = session.query(Viajante).all()

        return [
            {
                "id": v.id,
                "nome": v.nome,
                "email": v.email,
                "data_nascimento": v.data_nascimento,
                "total_viagens": v.total_viagens
            }
            for v in viajantes
        ]

@app.put("/viajantes/{id}")
def editar_viajante_api(id: int, data: ViajanteCreate):
    with Session(engine) as session:
        viajante = session.get(Viajante, id)
        if not viajante:
            raise HTTPException(status_code=404, detail="Viajante não encontrado")
        
        viajante.nome = data.nome
        viajante.email = data.email
        viajante.data_nascimento = data.data_nascimento
        
        session.commit()
        return {"message": "Viajante atualizado"}

@app.post("/viajantes")
def criar_viajante(data: ViajanteCreate):
    with Session(engine) as session:
        viajante = Viajante(
            nome=data.nome,
            email=data.email,
            data_nascimento=data.data_nascimento,
            total_viagens=0
        )

        session.add(viajante)
        session.commit()

        return {"message": "Viajante criado", "id": viajante.id}


@app.delete("/viajantes/{id}")
def apagar_viajante(id: int):
    with Session(engine) as session:
        viajante = session.get(Viajante, id)

        if not viajante:
            raise HTTPException(status_code=404, detail="Viajante não encontrado")

        session.delete(viajante)
        session.commit()

        return {"message": "Viajante apagado"}


# marcacoes

@app.post("/marcacoes")
def criar_marcacao(data: MarcacaoCreate):
    with Session(engine) as session:
        viajante = session.get(Viajante, data.viajante_id)
        viagem = session.get(Viagem, data.viagem_id)

        if not viajante or not viagem:
            raise HTTPException(status_code=404, detail="Dados inválidos")

        idade = calcular_idade(viajante.data_nascimento)

        restricao = viagem.restricao

        if restricao:
            if restricao.idade_min and idade < restricao.idade_min:
                raise HTTPException(status_code=400, detail="Idade abaixo do mínimo")

            if restricao.idade_max and idade > restricao.idade_max:
                raise HTTPException(status_code=400, detail="Idade acima do máximo")

        marcacao = Marcacao(
            viajante_id=data.viajante_id,
            viagem_id=data.viagem_id
        )

        session.add(marcacao)

        # aumenta contador de viagens
        viajante.total_viagens = (viajante.total_viagens or 0) + 1

        session.commit()

        return {"message": "Marcação criada"}


@app.get("/marcacoes")
def listar_marcacoes():
    with Session(engine) as session:
        marcacoes = session.query(Marcacao).all()

        return [
            {
                "id": m.id,
                "data_marcacao": m.data_marcacao,
                "viajante": {
                    "id": m.viajante.id,
                    "nome": m.viajante.nome,
                    "email": m.viajante.email,
                    "data_nascimento": m.viajante.data_nascimento
                },
                "viagem": {
                    "id": m.viagem.id,
                    "origem_temporal": m.viagem.origem_temporal,
                    "destino_temporal": m.viagem.destino_temporal,
                    "destino_espacial": m.viagem.destino_espacial,
                    "duracao_estadia": m.viagem.duracao_estadia
                }
            }
            for m in marcacoes
        ]



@app.delete("/marcacoes/{id}")
def apagar_marcacao(id: int):
    with Session(engine) as session:
        marcacao = session.get(Marcacao, id)

        if not marcacao:
            raise HTTPException(status_code=404, detail="Marcação não encontrada")

        session.delete(marcacao)
        session.commit()

        return {"message": "Marcação apagada"}
