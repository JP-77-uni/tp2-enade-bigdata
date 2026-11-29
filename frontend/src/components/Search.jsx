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
  const [carregando, setCarregando] = useState(false)

  async function pesquisar(paginaSolicitada = 1) {
    try {
      setErro('')
      setCarregando(true)

      const parametros = Object.fromEntries(
        Object.entries(filtros).filter(
          ([, valor]) => valor !== ''
        )
      )

      const resposta = await pesquisarQuestões({
        ...parametros,
        pagina: paginaSolicitada,
        tamanho: 10
      })

      setPagina(paginaSolicitada)
      setResultado(resposta)

    } catch {
      setErro('Não foi possível realizar a pesquisa.')
    } finally {
      setCarregando(false)
    }
  }

  async function adicionar(id) {
    try {
      await adicionarCarrinho(id)
      alert('Questão adicionada ao carrinho.')
    } catch {
      setErro('Não foi possível adicionar a questão ao carrinho.')
    }
  }

  function alterarFiltro(campo, valor) {
    setFiltros(atual => ({
      ...atual,
      [campo]: valor
    }))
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
            onChange={e => alterarFiltro('termo', e.target.value)}
            onKeyDown={e => {
              if (e.key === 'Enter') {
                pesquisar(1)
              }
            }}
            placeholder="Pesquise por assunto, competência ou palavra-chave"
          />

          <button
            disabled={carregando}
            onClick={() => pesquisar(1)}
          >
            {carregando ? 'Pesquisando...' : 'Pesquisar'}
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

            {resultado.questoes.length === 0 && (
              <p>Nenhuma questão encontrada.</p>
            )}

            {resultado.questoes.map(questao => (
              <QuestionCard
                key={questao.id}
                questao={questao}
                adicionar={adicionar}
              />
            ))}

            <div className="pagination">
              <button
                disabled={pagina <= 1 || carregando}
                onClick={() => pesquisar(pagina - 1)}
              >
                Anterior
              </button>

              <span>Página {pagina}</span>

              <button
                disabled={
                  carregando ||
                  pagina * resultado.tamanho >= resultado.total
                }
                onClick={() => pesquisar(pagina + 1)}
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