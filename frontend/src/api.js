import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8001'
})

api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

export async function login(usuario, senha) {
  const resposta = await api.post('/auth/login', {
    usuario,
    senha
  })

  localStorage.setItem('token', resposta.data.access_token)
  localStorage.setItem('perfil', resposta.data.perfil)
  localStorage.setItem('usuario', resposta.data.usuario)

  return resposta.data
}

export async function logout() {
  try {
    await api.post('/auth/logout')
  } finally {
    localStorage.removeItem('token')
    localStorage.removeItem('perfil')
    localStorage.removeItem('usuario')
  }
}

export async function pesquisarQuestões(filtros) {
  const resposta = await api.get('/questoes', {
    params: filtros
  })

  return resposta.data
}

export async function adicionarCarrinho(questao_id) {
  const resposta = await api.post('/carrinho', {
    questao_id
  })

  return resposta.data
}

export async function consultarCarrinho() {
  const resposta = await api.get('/carrinho')

  return resposta.data
}

export async function exportarQuestoes(questoes, formato) {
  const resposta = await api.post(
    '/exportacao',
    {
      questoes,
      formato
    },
    {
      responseType: 'blob'
    }
  )

  return resposta.data
}

export default api