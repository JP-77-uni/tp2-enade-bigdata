export default function Filters({ filtros, setFiltros }) {
  function alterar(campo, valor) {
    setFiltros(atual => ({
      ...atual,
      [campo]: valor
    }))
  }

  return (
    <aside className="filters">
      <h3>Filtros</h3>

      <label>Área</label>
      <input
        value={filtros.area}
        onChange={e => alterar('area', e.target.value)}
        placeholder="Ex.: Ciências Humanas"
      />

      <label>Curso</label>
      <input
        value={filtros.curso}
        onChange={e => alterar('curso', e.target.value)}
        placeholder="Ex.: Administração"
      />

      <label>Ano</label>
      <input
        type="number"
        value={filtros.ano}
        onChange={e => alterar('ano', e.target.value)}
        placeholder="2023"
      />

      <label>Tipo de questão</label>
      <select
        value={filtros.tipo_questao}
        onChange={e => alterar('tipo_questao', e.target.value)}
      >
        <option value="">Todos</option>
        <option value="objetiva">Objetiva</option>
        <option value="discursiva">Discursiva</option>
      </select>

      <label>Competência</label>
      <input
        value={filtros.competencia}
        onChange={e => alterar('competencia', e.target.value)}
        placeholder="Competência"
      />

      <button
        type="button"
        onClick={() => setFiltros({
          termo: '',
          area: '',
          curso: '',
          ano: '',
          tipo_questao: '',
          competencia: ''
        })}
      >
        Limpar filtros
      </button>
    </aside>
  )
}