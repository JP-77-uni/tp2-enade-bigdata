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
    imagem = pagina.get_pixmap(matrix=fitz.Matrix(2, 2))
    arquivo = Image.open(io.BytesIO(imagem.tobytes("png")))

    return pytesseract.image_to_string(arquivo, lang="por")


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


def limpar_texto(texto):
    texto = re.sub(
        r"(?i)(?:ENADE|EMADE|ADE|E)\s*2025",
        " ",
        texto
    )

    texto = re.sub(
        r"(?i)(?:ENADE|EMADE|ADE|E)2025",
        " ",
        texto
    )

    linhas = []

    for linha in texto.splitlines():
        linha = linha.strip()

        if not linha:
            continue

        if re.fullmatch(r"\*R\d+\*", linha, re.IGNORECASE):
            continue

        if re.fullmatch(r"\d{1,3}", linha):
            continue

        if re.fullmatch(
            r"(?:ENADE|EMADE|E|ADE)\d{0,4}",
            linha,
            re.IGNORECASE
        ):
            continue

        if re.fullmatch(r"[ENAD]", linha, re.IGNORECASE):
            continue

        if re.fullmatch(
            r"(?:ADMINISTRAÇÃO|ADMINISTRACAO|FORMAÇÃO GERAL|FORMACAO GERAL)",
            linha,
            re.IGNORECASE
        ):
            continue

        if re.search(
            r"R18012025|\.indb|09/10/2025|CAPA_1801_",
            linha,
            re.IGNORECASE
        ):
            continue

        if linha.lower() in {
            "área livre",
            "area livre",
            "rascunho"
        }:
            continue

        linhas.append(linha)

    return "\n".join(linhas).strip()


def cortar_conteudo_discursivo(texto):
    padroes = [
        r"(?im)^[ \t]*QUEST[ÃA]O\s+DISCURSIVA\b",
        r"(?im)^[ \t]*QUEST[ÕO]ES\s+DISCURSIVAS\b",
        r"(?im)^[ \t]*QUESTIONÁRIO\s+DE\s+PERCEPÇÃO\s+DA\s+PROVA\b",
        r"(?im)^[ \t]*AVALIAÇÃO\s+GLOBAL\s+DA\s+PROVA\b",
        r"(?im)^[ \t]*RASCUNHO[ \t]*$"
    ]

    limites = []

    for padrao in padroes:
        ocorrencia = re.search(padrao, texto)

        if ocorrencia:
            limites.append(ocorrencia.start())

    if limites:
        texto = texto[:min(limites)]

    return limpar_texto(texto)


def dividir_questoes(paginas):
    paginas_excluidas = set()

    for pagina in paginas:
        texto = pagina["texto"].upper()

        if (
            "AVALIAÇÃO GLOBAL DA PROVA" in texto
            or "QUESTIONÁRIO DE PERCEPÇÃO DA PROVA" in texto
        ):
            paginas_excluidas.add(pagina["pagina"])

    texto_completo = "\n".join(
        f"\n__PAGINA_{pagina['pagina']}__\n{pagina['texto']}"
        for pagina in paginas
    )

    padrao = re.compile(
        r"(?im)^[ \t]*QUEST[ÃA]O[ \t]*(\d{1,3})[ \t]*$"
    )

    ocorrencias = list(padrao.finditer(texto_completo))
    questoes = []

    for indice, ocorrencia in enumerate(ocorrencias):
        inicio = ocorrencia.end()

        fim = (
            ocorrencias[indice + 1].start()
            if indice + 1 < len(ocorrencias)
            else len(texto_completo)
        )

        marcadores = list(
            re.finditer(
                r"__PAGINA_(\d+)__",
                texto_completo[:ocorrencia.start()]
            )
        )

        pagina = (
            int(marcadores[-1].group(1))
            if marcadores
            else 1
        )

        if pagina in paginas_excluidas:
            continue

        conteudo = texto_completo[inicio:fim]

        conteudo = re.sub(
            r"__PAGINA_\d+__",
            "",
            conteudo
        )

        conteudo = cortar_conteudo_discursivo(conteudo)

        if len(conteudo) >= 30:
            questoes.append({
                "numero": int(ocorrencia.group(1)),
                "pagina": pagina,
                "texto": conteudo
            })

    return questoes


def extrair_alternativas(texto):
    padrao = re.compile(
        r"(?m)(?<!\S)([A-D])[.)]?\s+(?=\S)"
    )

    ocorrencias = []

    for ocorrencia in padrao.finditer(texto):
        letra = ocorrencia.group(1) or ocorrencia.group(2)

        ocorrencias.append({
            "letra": letra,
            "inicio": ocorrencia.start(),
            "fim": ocorrencia.end()
        })

    alternativas = {}

    for indice, ocorrencia in enumerate(ocorrencias):
        if ocorrencia["letra"] != "A":
            continue

        selecionadas = [ocorrencia]
        proxima_letra = "B"

        for seguinte in ocorrencias[indice + 1:]:
            if seguinte["letra"] != proxima_letra:
                break

            selecionadas.append(seguinte)

            if proxima_letra == "D":
                break

            proxima_letra = chr(ord(proxima_letra) + 1)

        if len(selecionadas) != 4:
            continue

        for posicao, alternativa in enumerate(selecionadas):
            inicio = alternativa["fim"]

            fim = (
                selecionadas[posicao + 1]["inicio"]
                if posicao + 1 < len(selecionadas)
                else len(texto)
            )

            conteudo = limpar_texto(texto[inicio:fim])

            alternativas[alternativa["letra"]] = conteudo

        break

    return alternativas


def classificar_tipo(alternativas):
    return "objetiva" if len(alternativas) == 4 else "discursiva"


def detectar_anulacao(texto):
    normalizado = texto.lower()

    termos = [
        "questão anulada",
        "questao anulada",
        "anulada"
    ]

    return any(termo in normalizado for termo in termos)


def extrair_documentos(caminho, metadados):
    caminho = Path(caminho)

    conteudo_pdf = caminho.read_bytes()
    pdf_hash = hashlib.sha256(conteudo_pdf).hexdigest()

    paginas = extrair_texto_pdf(caminho)
    documentos = []

    questoes = dividir_questoes(paginas)

    for questao in questoes:
        numero = questao["numero"]
        pagina = questao["pagina"]
        enunciado = questao["texto"]
        alternativas = extrair_alternativas(enunciado)

        documento = Question(
            id=gerar_id(pdf_hash, pagina, numero),
            texto_base="",
            enunciado=enunciado,
            alternativas=alternativas,
            gabarito=None,
            tipo_questao=classificar_tipo(alternativas),
            anulada=detectar_anulacao(enunciado),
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
            pagina_origem=pagina,
            texto_completo=enunciado
        )

        documentos.append(documento.model_dump())

    return documentos
