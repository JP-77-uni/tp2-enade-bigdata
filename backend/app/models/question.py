from typing import Literal

from pydantic import BaseModel, Field


class Question(BaseModel):
    id: str
    texto_base: str = ""
    enunciado: str
    alternativas: dict[str, str] = Field(default_factory=dict)
    gabarito: str | None = None
    tipo_questao: Literal["objetiva", "discursiva"]
    anulada: bool = False
    area: str
    curso: str
    ano: int
    tipo_prova: Literal["FG", "CE"]
    objetos_conhecimento: list[str] = Field(default_factory=list)
    competencias: list[str] = Field(default_factory=list)
    formulas_latex: list[str] = Field(default_factory=list)
    diagramas_mermaid: list[str] = Field(default_factory=list)
    tabelas_markdown: list[str] = Field(default_factory=list)
    pdf_origem: str
    pagina_origem: int
    texto_completo: str = ""