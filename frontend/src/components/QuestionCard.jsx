function renderDestaque(texto) {
  const partes = texto.split(/(<mark>.*?<\/mark>)/g)

  return partes.map((parte, indice) => {
    if (
      parte.startsWith('<mark>') &&
      parte.endsWith('</mark>')
    ) {
      return (
        <mark key={indice}>
          {parte.slice(6, -7)}
        </mark>
      )
    }

    return parte
  })
}


export default function QuestionCard({
  questao,
  adicionar
}) {
  const destaques = [
    ...(questao.destaques?.texto_base || []),
    ...(questao.destaques?.enunciado || []),
    ...(questao.destaques?.texto_completo || [])
  ]

  return (
    <article className="question-card">
      <div className="metadata">
        <span>{questao.curso}</span>
        <span>{questao.ano}</span>
        <span>{questao.tipo_questao}</span>
      </div>

      <h3>{questao.area}</h3>

      {questao.texto_base && (
        <p>{questao.texto_base}</p>
      )}

      <p>{questao.enunciado}</p>

      {questao.alternativas &&
        Object.entries(questao.alternativas).map(
          ([letra, texto]) => (
            <p key={letra}>
              <strong>{letra}.</strong> {texto}
            </p>
          )
        )
      }

      {destaques.length > 0 && (
        <div className="highlights">
          <strong>Trechos encontrados:</strong>

          {destaques.map((trecho, indice) => (
            <p key={indice}>
              {renderDestaque(trecho)}
            </p>
          ))}
        </div>
      )}

      {questao.anulada && (
        <strong className="anulada">
          Questão anulada
        </strong>
      )}

      <p className="source">
        Fonte: {questao.pdf_origem},
        página {questao.pagina_origem}
      </p>

      <button onClick={() => adicionar(questao.id)}>
        Adicionar ao carrinho
      </button>
    </article>
  )
}