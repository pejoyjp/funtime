import axios from 'axios'

const API_URL = 'http://localhost:8000/api'

// Create axios instance for questionnaire API
const questionnaireAPI = axios.create({
  baseURL: API_URL
})

// Add token to requests
questionnaireAPI.interceptors.request.use((config) => {
  // Get token from localStorage directly to avoid store issues during navigation
  const token = localStorage.getItem('access')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const getQuestionnaireQuestions = () => {
    return questionnaireAPI.get('/users/questionnaire/')
}

export const submitQuestionnaireAnswers = (data) => {
    return questionnaireAPI.post('/users/questionnaire/submit_answers/', data)
}

export const getUserAnswers = () => {
    return questionnaireAPI.get('/users/questionnaire/user_answers/')
}

export const getUserProfile = () => {
    return questionnaireAPI.get('/users/profile/')
}

export const updateUserProfile = (data) => {
    return questionnaireAPI.patch('/users/profile/', data)
}