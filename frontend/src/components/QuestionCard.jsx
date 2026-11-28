export default function QuestionCard({
  questao,
  adicionar
}) {
  return (
    <article className="question-card">
      <div className="metadata">
        <span>{questao.curso}</span>
        <span>{questao.ano}</span>
        <span>{questao.tipo_questao}</span>
      </div>

      <h3>{questao.area}</h3>

      <p>{questao.texto_base}</p>

      <p>{questao.enunciado}</p>

      {Object.entries(questao.alternativas || {}).map(
        ([letra, texto]) => (
          <p key={letra}>
            <strong>{letra}.</strong> {texto}
          </p>
        )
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