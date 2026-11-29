import { useEffect, useState } from 'react'

import api, {
  exportarQuestoes
} from '../api'


export default function Cart({ perfil }) {
  const [questoes, setQuestoes] = useState([])
  const [erro, setErro] = useState('')

  async function carregar() {
    try {
      const resposta = await api.get('/carrinho')

      setQuestoes(resposta.data.questoes || [])
      setErro('')
    } catch {
      setErro('Não foi possível carregar o carrinho.')
    }
  }

  useEffect(() => {
    carregar()
  }, [])

  async function remover(id) {
    try {
      await api.delete(`/carrinho/${id}`)
      await carregar()
    } catch {
      setErro('Não foi possível remover a questão.')
    }
  }

  async function exportar(formato) {
    try {
      const arquivo = await exportarQuestoes(
        questoes,
        formato
      )

      const url = URL.createObjectURL(arquivo)
      const link = document.createElement('a')

      link.href = url
      link.download = `simulado.${formato}`

      document.body.appendChild(link)
      link.click()
      link.remove()

      URL.revokeObjectURL(url)

    } catch {
      setErro('Não foi possível exportar o simulado.')
    }
  }

  return (
    <section className="cart">
      <h2>Meu carrinho</h2>

      <p>{questoes.length} questões selecionadas</p>

      {erro && <p className="error">{erro}</p>}

      {questoes.map(id => (
        <div key={id}>
          <span>{id}</span>

          <button onClick={() => remover(id)}>
            Remover
          </button>
        </div>
      ))}

      {perfil === 'professor' && (
        <>
          <button
            disabled={!questoes.length}
            onClick={() => exportar('pdf')}
          >
            Exportar PDF
          </button>

          <button
            disabled={!questoes.length}
            onClick={() => exportar('json')}
          >
            Exportar JSON
          </button>
        </>
      )}
    </section>
  )
}