/**
 * Axios HTTP client with JWT auto-injection.
 * All API calls go through this instance — never use raw fetch() or axios directly.
 * The request interceptor reads the JWT from localStorage and attaches it.
 */
import axios from 'axios'

const client = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 30000, // 30s — generous for HuggingFace local inference
})

// Attach JWT to every request automatically
client.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// On 401, clear stored token and redirect to login
client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default client
