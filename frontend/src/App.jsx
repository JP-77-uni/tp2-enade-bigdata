import { useState } from 'react'

import Login from './components/Login'
import Search from './components/Search'
import Cart from './components/Cart'

import './style.css'


export default function App() {
  const [usuario, setUsuario] = useState(
    localStorage.getItem('token')
      ? {
          usuario: localStorage.getItem('usuario'),
          perfil: localStorage.getItem('perfil')
        }
      : null
  )

  const [aba, setAba] = useState('busca')

  function sair() {
    localStorage.clear()
    setUsuario(null)
  }

  if (!usuario) {
    return <Login onLogin={setUsuario} />
  }

  return (
    <>
      <header className="header">
        <h2>ENADE Search</h2>

        <span>
          {usuario.usuario} · {usuario.perfil}
        </span>

        <nav>
          <button onClick={() => setAba('busca')}>
            Pesquisa
          </button>

          <button onClick={() => setAba('carrinho')}>
            Carrinho
          </button>

          {usuario.perfil === 'professor' && (
            <a href="http://localhost:8000/docs" target="_blank">
              API
            </a>
          )}

          <button onClick={sair}>
            Sair
          </button>
        </nav>
      </header>

      {aba === 'busca' && <Search />}
      {aba === 'carrinho' && <Cart />}
    </>
  )
}