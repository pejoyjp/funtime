<template>
  <div style="padding: 32px; max-width: 1200px; margin: 0 auto;">
    <!-- Navigation Bar -->
    <div style="display: flex; margin-bottom: 20px;">
      <a-menu mode="horizontal" theme="light" selected-keys="['recommendations']" @menu-item-click="handleMenuClick">
        <a-menu-item key="home">Home</a-menu-item>
        <a-menu-item key="activities">Activities</a-menu-item>
        <a-menu-item key="features">Features</a-menu-item>
        <a-menu-item key="about">About</a-menu-item>
        <a-menu-item key="faq">FAQ</a-menu-item>
        <a-menu-item key="login" v-if="!authStore.isAuthenticated">Login</a-menu-item>
      </a-menu>
      <UserMenu v-if="authStore.isAuthenticated"/>
    </div>
    
    <div class="recommendations-container">
      <!-- Header Section -->
      <div class="header-section">
        <a-card :bordered="false" class="header-card">
          <div class="flex justify-between items-center">
            <div>
              <h1 class="page-title">Your Personalized Recommendations</h1>
              <p class="page-subtitle">Activities picked just for you based on your preferences</p>
            </div>
          </div>
        </a-card>
      </div>

    <div v-if="loading" style="text-align: center; padding: 48px 0;">
      <a-spin size="large" />
      <p style="margin-top: 16px; color: #86909c;">Loading your recommendations...</p>
    </div>

    <div v-else-if="recommendations.length > 0">
      <a-row :gutter="24">
        <a-col 
          v-for="activity in recommendations" 
          :key="activity.id" 
          :xs="24" 
          :sm="12" 
          :md="8" 
          :lg="8"
          style="margin-bottom: 24px;"
        >
          <a-card 
            hoverable
            class="activity-card"
            @click="viewActivity(activity.id)"
            :bordered="false"
          >
            <template #cover>
              <div style="height: 200px; position: relative; background: #f0f0f0; display: flex; align-items: center; justify-content: center;">
                <img 
                  v-if="activity.img" 
                  :src="activity.img" 
                  :alt="activity.title"
                  style="width: 100%; height: 100%; object-fit: cover;"
                />
                <icon-image v-else style="font-size: 48px; color: #ccc;" />
                
                <!-- Recommendation Badge -->
                <a-tag 
                  color="blue" 
                  style="position: absolute; top: 8px; right: 8px; font-size: 12px;"
                >
                  Recommended
                </a-tag>
              </div>
            </template>
            
            <a-card-meta 
              :title="activity.title"
              :description="activity.activity_type"
            />
            
            <div style="margin-top: 16px;">
              <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
                <div style="display: flex; align-items: center;">
                  <a-rate 
                    v-if="activity.rating" 
                    :model-value="parseFloat(activity.rating)" 
                    readonly 
                    :count="5" 
                    size="small"
                  />
                  <span style="margin-left: 8px; font-size: 13px; color: #86909c;">
                    {{ activity.rating }}/5 ({{ activity.reviews }} reviews)
                  </span>
                </div>
                <a-tag 
                  v-if="activity.open_status" 
                  :color="activity.open_status === 'Open now' ? 'green' : 'orange'"
                >
                  {{ activity.open_status }}
                </a-tag>
              </div>
              
              <div style="display: flex; align-items: center; margin-bottom: 12px;">
                <icon-location style="margin-right: 4px; color: #86909c;" />
                <span style="font-size: 13px; color: #86909c;">{{ activity.location }}</span>
              </div>
              
              <a-card style="background: #f7f8fa; margin-bottom: 12px;" :bordered="false">
                <div style="padding: 8px;">
                  <div style="font-size: 13px; font-weight: 500; color: #1d2129; margin-bottom: 4px;">Price</div>
                  <div style="font-size: 13px; color: #4e5969;">{{ activity.price }}</div>
                </div>
              </a-card>

              <!-- Quick Actions -->
              <a-space>
                <a-button 
                  size="small" 
                  @click.stop="likeActivity(activity.id)"
                  :type="activity.isLiked ? 'primary' : 'default'"
                >
                  <template #icon>
                    <icon-heart-fill v-if="activity.isLiked" />
                    <icon-heart v-else />
                  </template>
                </a-button>
                
                <a-button 
                  size="small" 
                  @click.stop="bookmarkActivity(activity.id)"
                  :type="activity.isBookmarked ? 'primary' : 'default'"
                >
                  <template #icon>
                    <icon-bookmark />
                  </template>
                </a-button>
              </a-space>
            </div>
          </a-card>
        </a-col>
      </a-row>

      <!-- Load More Button -->
      <div style="text-align: center; margin-top: 32px;" v-if="hasMore">
        <a-button 
          @click="loadMore" 
          size="large"
          :loading="loadingMore"
        >
          Load More Recommendations
        </a-button>
      </div>
    </div>

    <div v-else-if="!loading">
      <a-empty 
        description="No recommendations available yet"
        style="padding: 48px 0;"
      >
        <template #image>
          <icon-question-circle style="font-size: 64px; color: #e5e6eb;" />
        </template>
        
        <div style="margin-top: 16px;">
          <p style="color: #86909c; margin-bottom: 24px;">
            We need to learn about your preferences to provide recommendations.
          </p>
          <a-space>
            <a-button 
              type="primary" 
              @click="goToQuestionnaire"
              v-if="!user?.completed_questionnaire"
            >
              Complete Questionnaire
            </a-button>
            
            <a-button 
              @click="likeActivities"
              v-else
            >
              Like Some Activities
            </a-button>
            
            <a-button @click="browseActivities">
              Browse All Activities
            </a-button>
          </a-space>
        </div>
      </a-empty>
    </div>
  </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { 
  IconHeart, 
  IconHeartFill, 
  IconBookmark, 
  IconQuestionCircle,
  IconImage,
  IconLocation
} from '@arco-design/web-vue/es/icon'
import { getPersonalizedRecommendations } from '../api/activities'
import { likeActivity as likeActivityAPI, bookmarkActivity as bookmarkActivityAPI } from '../api/activities'
import { getUserProfile } from '../api/questionnaire'
import { useAuthStore } from '../stores/auth'
import UserMenu from '../components/user/UserMenu.vue'

const router = useRouter()
const authStore = useAuthStore()

const recommendations = ref([])
const loading = ref(true)
const loadingMore = ref(false)
const hasMore = ref(false)
const user = ref(null)

const viewActivity = (activityId) => {
  router.push(`/activities/${activityId}`)
}

const likeActivity = async (activityId) => {
  try {
    const response = await likeActivityAPI(activityId)
    
    // Update local state
    const activity = recommendations.value.find(a => a.id === activityId)
    if (activity) {
      activity.isLiked = response.data.liked
    }
  } catch (error) {
    console.error('Failed to like activity:', error)
  }
}

const bookmarkActivity = async (activityId) => {
  try {
    const response = await bookmarkActivityAPI(activityId)
    
    // Update local state
    const activity = recommendations.value.find(a => a.id === activityId)
    if (activity) {
      activity.isBookmarked = response.data.bookmarked
    }
  } catch (error) {
    console.error('Failed to bookmark activity:', error)
  }
}

const loadRecommendations = async () => {
  try {
    console.log('Loading recommendations...')
    const response = await getPersonalizedRecommendations()
    console.log('API response:', response.data)
    console.log('Number of recommendations:', response.data.length)
    recommendations.value = response.data.map(activity => ({
      ...activity,
      isLiked: false, // TODO: Get actual like status from API
      isBookmarked: false // TODO: Get actual bookmark status from API
    }))
    console.log('Recommendations loaded:', recommendations.value.length)
  } catch (error) {
    console.error('Failed to load recommendations:', error)
    console.error('Error details:', error.response?.data || error.message)
    recommendations.value = []
  }
}

const loadMore = async () => {
  loadingMore.value = true
  // TODO: Implement pagination
  loadingMore.value = false
}

const goToQuestionnaire = () => {
  router.push('/questionnaire')
}

const likeActivities = () => {
  router.push('/activities')
}

const browseActivities = () => {
  router.push('/activities')
}

onMounted(async () => {
  try {
    // Load user profile to check questionnaire status
    console.log('Loading user profile...')
    const userResponse = await getUserProfile()
    user.value = userResponse.data
    console.log('User profile loaded:', user.value)
    console.log('Questionnaire completed:', user.value.completed_questionnaire)
    
    // Load recommendations
    await loadRecommendations()
  } catch (error) {
    console.error('Failed to load user data:', error)
    console.error('Error details:', error.response?.data || error.message)
  } finally {
    loading.value = false
    console.log('Loading completed. Final state:', {
      recommendations: recommendations.value.length,
      user: user.value,
      loading: loading.value
    })
  }
})

const handleMenuClick = (key) => {
  if (key === 'home') {
    router.push('/')
  } else if (key === 'activities') {
    router.push('/activities')
  } else if (key === 'features') {
    router.push('/features')
  } else if (key === 'about') {
    router.push('/about')
  } else if (key === 'faq') {
    router.push('/faq')
  } else if (key === 'login') {
    router.push('/login')
  }
}
</script>

<style scoped>
.activity-card {
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.activity-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}
</style>