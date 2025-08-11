import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import Home from '../views/Home.vue'
import Activities from '../views/Activities.vue'
import ActivityDetail from '../views/ActivityDetail.vue'
import ActivitiesMap from '../views/ActivitiesMap.vue'
import Questionnaire from '../views/Questionnaire.vue'
import Recommendations from '../views/Recommendations.vue'
import Profile from '../views/Profile.vue'
import Features from '../views/Features.vue'
import About from '../views/About.vue'
import FAQ from '../views/FAQ.vue'
import { useAuthStore } from '../stores/auth'
import { getUserProfile } from '../api/questionnaire'

const routes = [
  { path: '/', component: Home, meta: { requiresAuth: true } },
  { path: '/login', component: Login }, 
  { path: '/register', component: Register }, 
  { path: '/activities', component: Activities, meta: { requiresAuth: true } },
  { path: '/activities/:id', component: ActivityDetail, meta: { requiresAuth: true } },
  { path: '/activities-map', component: ActivitiesMap, meta: { requiresAuth: true } },
  { path: '/questionnaire', component: Questionnaire, meta: { requiresAuth: true } },
  { path: '/recommendations', component: Recommendations, meta: { requiresAuth: true } },
  { path: '/profile', component: Profile, meta: { requiresAuth: true } },
  { path: '/features', component: Features, meta: { requiresAuth: true } },
  { path: '/about', component: About, meta: { requiresAuth: true } },
  { path: '/faq', component: FAQ, meta: { requiresAuth: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to, from, next) => {
  try {
    // Skip auth check for public routes
    if (!to.meta.requiresAuth) {
      next()
      return
    }
    
    const authStore = useAuthStore()
    
    // Check if user is authenticated
    if (!authStore.access) {
      next('/login')
      return
    }
    
    // Allow all authenticated users to access any page initially
    // This prevents white screen issues during development
    next()
    
  } catch (error) {
    // If any error occurs, allow navigation to prevent infinite loops
    console.error('Router guard error:', error)
    next()
  }
})

export default router