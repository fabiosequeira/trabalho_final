from sqlalchemy import Boolean, Column, Date, Integer, String, Text,ForeignKey, DateTime
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime


class Base(DeclarativeBase):
    pass

class Viagem(Base):    
    __tablename__ = 'viagens'

    id = Column(Integer, primary_key=True, autoincrement=True)
    origem_temporal = Column(Date)
    destino_temporal = Column(Date)
    destino_espacial = Column(String(50))  
    duracao_estadia = Column(Integer)
    max_viajantes = Column(Integer)
    
    marcacoes = relationship('Marcacao', back_populates='viagem')
    restricao = relationship('Restricao', back_populates='viagem', uselist=False)


class Viajante(Base):
    __tablename__ = 'viajantes'
    id = Column(Integer, primary_key=True)
    nome = Column(String)
    email = Column(String)
    data_nascimento = Column(Date)
    total_viagens = Column(Integer, default=0)
    marcacoes = relationship('Marcacao', back_populates='viajante')
    
    
class Marcacao(Base):
    __tablename__ = 'marcacoes'

    id = Column(Integer, primary_key=True, autoincrement=True)
    viajante_id = Column(Integer, ForeignKey('viajantes.id'))
    viagem_id = Column(Integer, ForeignKey('viagens.id'))
    data_marcacao = Column(DateTime, default=datetime.utcnow)
    viajante = relationship('Viajante', back_populates='marcacoes')
    viagem = relationship('Viagem', back_populates='marcacoes')    
    
class Restricao(Base):
    __tablename__ = 'restricoes'

    id = Column(Integer, primary_key=True, autoincrement=True)
    viagem_id = Column(Integer, ForeignKey('viagens.id'))

    idade_min = Column(Integer, nullable=True)
    idade_max = Column(Integer, nullable=True)
    proibido_eventos_historicos = Column(Boolean, default=False)
    requisitos_fisicos_psicologicos = Column(Text)

    viagem = relationship('Viagem', back_populates='restricao')