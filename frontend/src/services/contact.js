import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.code === 'ECONNABORTED') {
      return Promise.reject(new Error('Request timed out. Please try again.'))
    }
    if (!error.response) {
      return Promise.reject(new Error('Network error. Please check your connection.'))
    }
    return Promise.reject(error)
  }
)

export const contactService = {
  getAll(params = {}) {
    return apiClient.get('/contacts', { params })
  },

  getById(id) {
    return apiClient.get(`/contacts/${id}`)
  },

  create(data) {
    return apiClient.post('/contacts', data)
  },

  update(id, data) {
    return apiClient.put(`/contacts/${id}`, data)
  },

  delete(id) {
    return apiClient.delete(`/contacts/${id}`)
  },

  search(query, params = {}) {
    return apiClient.get('/contacts', { params: { q: query, ...params } })
  },
}

export default apiClient
