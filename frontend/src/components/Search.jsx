import { useState } from 'react'
import {
  pesquisarQuestões,
  adicionarCarrinho
} from '../api'

import Filters from './Filters'
import QuestionCard from './QuestionCard'

export default function Search() {
  const [filtros, setFiltros] = useState({
    termo: '',
    area: '',
    curso: '',
    ano: '',
    tipo_questao: '',
    competencia: ''
  })

  const [resultado, setResultado] = useState(null)
  const [pagina, setPagina] = useState(1)
  const [erro, setErro] = useState('')

  async function pesquisar() {
    try {
      setErro('')

      const resposta = await pesquisarQuestões({
        ...filtros,
        ano: filtros.ano || undefined,
        pagina,
        tamanho: 10
      })

      setResultado(resposta)
    } catch {
      setErro('Não foi possível realizar a pesquisa.')
    }
  }

  async function adicionar(id) {
    await adicionarCarrinho(id)
    alert('Questão adicionada ao carrinho.')
  }

  return (
    <main className="layout">
      <Filters
        filtros={filtros}
        setFiltros={setFiltros}
      />

      <section className="results">
        <h1>Buscar questões ENADE</h1>

        <div className="search-bar">
          <input
            value={filtros.termo}
            onChange={e => setFiltros({
              ...filtros,
              termo: e.target.value
            })}
            placeholder="Pesquise por assunto, competência ou palavra-chave"
          />

          <button onClick={() => {
            setPagina(1)
            pesquisar()
          }}>
            Pesquisar
          </button>
        </div>

        {erro && <p className="error">{erro}</p>}

        {resultado && (
          <>
            <p>
              {resultado.total} questões encontradas
            </p>

            <p>
              Fonte: {resultado.origem}
            </p>

            {resultado.questoes.map(questao => (
              <QuestionCard
                key={questao.id}
                questao={questao}
                adicionar={adicionar}
              />
            ))}

            <div className="pagination">
              <button
                disabled={pagina <= 1}
                onClick={async () => {
                  const novaPagina = pagina - 1
                  setPagina(novaPagina)

                  const resposta = await pesquisarQuestões({
                    ...filtros,
                    ano: filtros.ano || undefined,
                    pagina: novaPagina,
                    tamanho: 10
                  })

                  setResultado(resposta)
                }}
              >
                Anterior
              </button>

              <span>Página {pagina}</span>

              <button
                disabled={resultado.questoes.length < 10}
                onClick={async () => {
                  const novaPagina = pagina + 1
                  setPagina(novaPagina)

                  const resposta = await pesquisarQuestões({
                    ...filtros,
                    ano: filtros.ano || undefined,
                    pagina: novaPagina,
                    tamanho: 10
                  })

                  setResultado(resposta)
                }}
              >
                Próxima
              </button>
            </div>
          </>
        )}
      </section>
    </main>
  )
}