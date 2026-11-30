import io
import json

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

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

    documento = canvas.Canvas(
        buffer,
        pagesize=A4
    )

    largura, altura = A4
    y = altura - 50

    for indice, questao in enumerate(questoes, start=1):
        if y < 120:
            documento.showPage()
            y = altura - 50

        documento.setFont("Helvetica-Bold", 12)
        documento.drawString(
            40,
            y,
            f"Questão {indice}"
        )

        y -= 25

        documento.setFont("Helvetica", 9)

        texto = questao.get("enunciado", "")
        palavras = texto.split()
        linha = ""

        for palavra in palavras:
            if len(linha) + len(palavra) > 90:
                documento.drawString(
                    40,
                    y,
                    linha
                )
                y -= 14
                linha = palavra

                if y < 50:
                    documento.showPage()
                    y = altura - 50
            else:
                linha += " " + palavra if linha else palavra

        if linha:
            documento.drawString(40, y, linha)
            y -= 25

    documento.save()

    buffer.seek(0)

    return buffer.read()