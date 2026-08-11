from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .extensions import db


class Usuario(db.Model):
    __tablename__ = "usuarios"

    google_id: Mapped[str] = mapped_column(String, primary_key=True)
    nome: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False)
    primeiro_acesso: Mapped[datetime] = mapped_column(DateTime, nullable=False)


class Acesso(db.Model):
    __tablename__ = "acessos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    google_id: Mapped[str] = mapped_column(
        String, ForeignKey("usuarios.google_id"), nullable=False
    )
    nome: Mapped[str] = mapped_column(String, nullable=False)
    acessado_em: Mapped[datetime] = mapped_column(DateTime, nullable=False)

