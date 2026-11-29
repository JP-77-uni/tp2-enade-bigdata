import hashlib
import io
import re

from pathlib import Path

import fitz
import pytesseract

from PIL import Image

from app.models.question import Question


def gerar_id(pdf_hash, pagina, numero):
    valor = f"{pdf_hash}:{pagina}:{numero}"
    return hashlib.sha256(valor.encode()).hexdigest()


def extrair_ocr(pagina):
    imagem = pagina.get_pixmap(
        matrix=fitz.Matrix(2, 2)
    )

    arquivo = Image.open(
        io.BytesIO(imagem.tobytes("png"))
    )

    return pytesseract.image_to_string(
        arquivo,
        lang="por"
    )


def extrair_texto_pdf(caminho):
    paginas = []

    with fitz.open(caminho) as documento:
        for numero, pagina in enumerate(documento, start=1):
            texto = pagina.get_text("text")

            if len(texto.strip()) < 30:
                texto = extrair_ocr(pagina)

            paginas.append({
                "pagina": numero,
                "texto": texto.strip()
            })

    return paginas


def dividir_questoes(texto):
    padrao = re.compile(
        r"(?m)^\s*(?:QUESTÃO\s*)?(\d{1,3})[\s.)-]+",
        re.IGNORECASE
    )

    ocorrencias = list(padrao.finditer(texto))
    questoes = []

    for indice, ocorrencia in enumerate(ocorrencias):
        inicio = ocorrencia.start()

        fim = (
            ocorrencias[indice + 1].start()
            if indice + 1 < len(ocorrencias)
            else len(texto)
        )

        conteudo = texto[inicio:fim].strip()

        if len(conteudo) >= 30:
            questoes.append({
                "numero": int(ocorrencia.group(1)),
                "texto": conteudo
            })

    return questoes


def extrair_alternativas(texto):
    padrao = re.compile(
        r"(?m)^\s*([A-E])[\).]\s*(.+?)(?=\n\s*[A-E][\).]|\Z)",
        re.DOTALL
    )

    return {
        letra: conteudo.strip()
        for letra, conteudo in padrao.findall(texto)
    }


def classificar_tipo(alternativas):
    return "objetiva" if len(alternativas) >= 2 else "discursiva"


def detectar_anulacao(texto):
    normalizado = texto.lower()

    termos = [
        "questão anulada",
        "questao anulada",
        "questão anulada.",
        "questao anulada.",
        "anulada"
    ]

    return any(termo in normalizado for termo in termos)


def extrair_documentos(caminho, metadados):
    caminho = Path(caminho)

    conteudo_pdf = caminho.read_bytes()
    pdf_hash = hashlib.sha256(conteudo_pdf).hexdigest()

    paginas = extrair_texto_pdf(caminho)
    documentos = []

    for pagina in paginas:
        questoes = dividir_questoes(pagina["texto"])

        for questao in questoes:
            alternativas = extrair_alternativas(
                questao["texto"]
            )

            numero = questao["numero"]

            documento = Question(
                id=gerar_id(
                    pdf_hash,
                    pagina["pagina"],
                    numero
                ),
                texto_base="",
                enunciado=questao["texto"],
                alternativas=alternativas,
                gabarito=None,
                tipo_questao=classificar_tipo(alternativas),
                anulada=detectar_anulacao(questao["texto"]),
                area=metadados["area"],
                curso=metadados["curso"],
                ano=metadados["ano"],
                tipo_prova=metadados["tipo_prova"],
                objetos_conhecimento=metadados.get(
                    "objetos_conhecimento",
                    []
                ),
                competencias=metadados.get(
                    "competencias",
                    []
                ),
                formulas_latex=[],
                diagramas_mermaid=[],
                tabelas_markdown=[],
                pdf_origem=caminho.name,
                pagina_origem=pagina["pagina"],
                texto_completo=questao["texto"]
            )

            documentos.append(
                documento.model_dump()
            )

    return documentos