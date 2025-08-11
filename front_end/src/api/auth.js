import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000/api/users/',
})


export const register = (data) => api.post('register/', data)
export const login = (data) => api.post('token/', data)
export const refresh = (data) => api.post('refresh/', data)











