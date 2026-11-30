import { useState } from 'react'

import Login from './components/Login'
import Search from './components/Search'
import Cart from './components/Cart'
import { logout } from './api'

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

  async function sair() {
    try {
      await logout()
    } catch {
      localStorage.removeItem('token')
      localStorage.removeItem('perfil')
      localStorage.removeItem('usuario')
    }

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

          <button onClick={sair}>
            Sair
          </button>
        </nav>
      </header>

      {aba === 'busca' && <Search />}

      {aba === 'carrinho' && (
        <Cart perfil={usuario.perfil} />
      )}
    </>
  )
}