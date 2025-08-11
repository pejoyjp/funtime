import axios from 'axios'

const API_URL = 'http://localhost:8000/api'

// Add token to requests
axios.interceptors.request.use((config) => {
  const token = localStorage.getItem('access')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const getActivities = () => {
    return axios.get(`${API_URL}/activities/`)
}

export const getActivity = (id) => {
    return axios.get(`${API_URL}/activities/${id}/`)
}

export const getRecommendations = (activityId) => {
    return axios.get(`${API_URL}/activities/${activityId}/recommendations/`)
}

export const likeActivity = (activityId) => {
    return axios.post(`${API_URL}/activities/${activityId}/like/`)
}

export const bookmarkActivity = (activityId) => {
    return axios.post(`${API_URL}/activities/${activityId}/bookmark/`)
}

export const getPersonalizedRecommendations = () => {
    return axios.get(`${API_URL}/activities/personalized/`)
}

// Comment API functions
export const getComments = (activityId) => {
    return axios.get(`${API_URL}/activities/${activityId}/comments/`)
}

export const addComment = (activityId, content) => {
    return axios.post(`${API_URL}/activities/${activityId}/comments/`, {
        content
    })
}

export const updateComment = (commentId, content) => {
    return axios.patch(`${API_URL}/comments/${commentId}/`, {
        content
    })
}

export const deleteComment = (commentId) => {
    return axios.delete(`${API_URL}/comments/${commentId}/`)
}

export const replyToComment = (commentId, content) => {
    return axios.post(`${API_URL}/comments/${commentId}/reply/`, {
        content
    })
}