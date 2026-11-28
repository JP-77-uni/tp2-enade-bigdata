import { useState } from 'react'
import { login } from '../api'

export default function Login({ onLogin }) {
  const [usuario, setUsuario] = useState('')
  const [senha, setSenha] = useState('')
  const [erro, setErro] = useState('')

  async function entrar(evento) {
    evento.preventDefault()
    setErro('')

    try {
      const dados = await login(usuario, senha)
      onLogin(dados)
    } catch {
      setErro('Usuário ou senha inválidos.')
    }
  }

  return (
    <main className="login">
      <form onSubmit={entrar}>
        <h1>ENADE Search</h1>
        <p>Plataforma de busca de questões do ENADE</p>

        <label>Usuário</label>
        <input
          value={usuario}
          onChange={e => setUsuario(e.target.value)}
          required
        />

        <label>Senha</label>
        <input
          type="password"
          value={senha}
          onChange={e => setSenha(e.target.value)}
          required
        />

        {erro && <p className="error">{erro}</p>}

        <button type="submit">Entrar</button>
      </form>
    </main>
  )
}