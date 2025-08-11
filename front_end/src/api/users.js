import axios from 'axios'

const API_URL = 'http://localhost:8000/api/users'

// Add token to requests
axios.interceptors.request.use((config) => {
  const token = localStorage.getItem('access')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const getUserProfile = () => {
    return axios.get(`${API_URL}/profile/`)
}

export const updateUserProfile = (profileData) => {
    return axios.patch(`${API_URL}/profile/`, profileData)
}

export const getUserStatus = () => {
    return axios.get(`${API_URL}/status/`)
}

export const updateUserStatus = (statusData) => {
    return axios.patch(`${API_URL}/status/`, statusData)
}