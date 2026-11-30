import io
import json
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.elastic import elastic, INDICE


def buscar_questoes(ids):
    documentos = []

    for identificador in ids:
        try:
            resultado = elastic.get(
                index=INDICE,
                id=identificador
            )

            documentos.append(resultado["_source"])

        except Exception:
            continue

    return documentos


def exportar_json(questoes):
    return json.dumps(
        questoes,
        ensure_ascii=False,
        indent=2
    ).encode("utf-8")


def exportar_pdf(questoes):
    buffer = io.BytesIO()

    documento = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=22 * mm,
        bottomMargin=20 * mm,
        title="Simulado ENADE",
        author="Plataforma ENADE"
    )

    estilos = getSampleStyleSheet()

    titulo = ParagraphStyle(
        "TituloSimulado",
        parent=estilos["Title"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=8 * mm
    )

    subtitulo = ParagraphStyle(
        "SubtituloSimulado",
        parent=estilos["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#555555"),
        spaceAfter=8 * mm
    )

    titulo_questao = ParagraphStyle(
        "TituloQuestao",
        parent=estilos["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=5 * mm,
        spaceAfter=4 * mm
    )

    texto_base = ParagraphStyle(
        "TextoBase",
        parent=estilos["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=9,
        leading=13,
        alignment=TA_LEFT,
        textColor=colors.HexColor("#555555"),
        spaceAfter=4 * mm
    )

    enunciado = ParagraphStyle(
        "EnunciadoQuestao",
        parent=estilos["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        alignment=TA_LEFT,
        spaceAfter=5 * mm
    )

    alternativa = ParagraphStyle(
        "AlternativaQuestao",
        parent=estilos["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        leftIndent=5 * mm,
        firstLineIndent=-5 * mm,
        spaceAfter=3 * mm
    )

    informacao = ParagraphStyle(
        "InformacaoQuestao",
        parent=estilos["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#555555"),
        spaceAfter=3 * mm
    )

    gabarito_estilo = ParagraphStyle(
        "GabaritoQuestao",
        parent=estilos["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#176B3A"),
        spaceBefore=3 * mm,
        spaceAfter=5 * mm
    )

    def formatar_texto(valor):
        texto = escape(str(valor or ""))
        return texto.replace("\n", "<br/>")

    def desenhar_rodape(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#777777"))
        canvas.drawString(
            20 * mm,
            12 * mm,
            "Plataforma de Busca e Indexação ENADE"
        )
        canvas.drawRightString(
            A4[0] - 20 * mm,
            12 * mm,
            f"Página {doc.page}"
        )
        canvas.restoreState()

    elementos = [
        Paragraph("SIMULADO ENADE", titulo),
        Paragraph(
            f"Total de questões: {len(questoes)}",
            subtitulo
        )
    ]

    for indice, questao in enumerate(questoes, start=1):
        elementos.append(
            Paragraph(
                f"Questão {indice}",
                titulo_questao
            )
        )

        metadados = []

        if questao.get("curso"):
            metadados.append(f"Curso: {formatar_texto(questao['curso'])}")

        if questao.get("area"):
            metadados.append(f"Área: {formatar_texto(questao['area'])}")

        if questao.get("ano"):
            metadados.append(f"Ano: {formatar_texto(questao['ano'])}")

        if questao.get("tipo_prova"):
            metadados.append(
                f"Tipo de prova: {formatar_texto(questao['tipo_prova'])}"
            )

        if metadados:
            elementos.append(
                Paragraph(
                    " | ".join(metadados),
                    informacao
                )
            )

        if questao.get("anulada"):
            elementos.append(
                Paragraph(
                    "<b>Questão anulada</b>",
                    informacao
                )
            )

        base = questao.get("texto_base", "")

        if base:
            elementos.append(
                Paragraph(
                    f"<b>Texto-base:</b><br/>{formatar_texto(base)}",
                    texto_base
                )
            )

        texto = questao.get("enunciado", "")

        texto = re.split(
            r"(?m)^[ \t]*A(?:[\t.)][ \t]*|[ ]{2,})",
            texto,
            maxsplit=1
        )[0].strip()

        if texto:
            elementos.append(
                Paragraph(
                    formatar_texto(texto),
                    enunciado
                )
            )

        alternativas = questao.get("alternativas") or {}

        if isinstance(alternativas, dict):
            for letra in sorted(alternativas):
                conteudo = alternativas[letra]

                elementos.append(
                    Paragraph(
                        f"<b>{formatar_texto(letra)})</b> "
                        f"{formatar_texto(conteudo)}",
                        alternativa
                    )
                )

        gabarito = questao.get("gabarito")

        if gabarito:
            elementos.append(
                Paragraph(
                    f"Gabarito: {formatar_texto(gabarito)}",
                    gabarito_estilo
                )
            )
        else:
            elementos.append(
                Paragraph(
                    "Gabarito: não disponível",
                    informacao
                )
            )

        elementos.append(Spacer(1, 5 * mm))

        if indice < len(questoes):
            separador = Table(
                [[""]],
                colWidths=[170 * mm],
                rowHeights=[1]
            )

            separador.setStyle(
                TableStyle([
                    (
                        "LINEBELOW",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.HexColor("#CCCCCC")
                    )
                ])
            )

            elementos.append(separador)
            elementos.append(Spacer(1, 3 * mm))

    documento.build(
        elementos,
        onFirstPage=desenhar_rodape,
        onLaterPages=desenhar_rodape
    )

    buffer.seek(0)

    return buffer.read()