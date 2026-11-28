import { useEffect, useState } from 'react'
import api, { exportarQuestoes } from '../api'

export default function Cart() {
  const [questoes, setQuestoes] = useState([])

  async function carregar() {
    const resposta = await api.get('/carrinho')
    setQuestoes(resposta.data.questoes)
  }

  useEffect(() => {
    carregar()
  }, [])

  async function remover(id) {
    await api.delete(`/carrinho/${id}`)
    carregar()
  }

  async function exportar(formato) {
    const arquivo = await exportarQuestoes(
      questoes,
      formato
    )

    const url = URL.createObjectURL(arquivo)
    const link = document.createElement('a')

    link.href = url
    link.download = `simulado.${formato}`
    link.click()

    URL.revokeObjectURL(url)
  }

  return (
    <section className="cart">
      <h2>Meu carrinho</h2>

      <p>{questoes.length} questões selecionadas</p>

      {questoes.map(id => (
        <div key={id}>
          <span>{id}</span>
          <button onClick={() => remover(id)}>
            Remover
          </button>
        </div>
      ))}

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
    </section>
  )
}