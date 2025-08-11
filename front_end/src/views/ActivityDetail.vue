<template>
  <div class="activity-detail-container" v-if="activity">
    <!-- Navigation Bar -->
    <div style="display: flex; margin-bottom: 20px;">
      <a-menu mode="horizontal" theme="light" selected-keys="['activities']" @menu-item-click="handleMenuClick">
        <a-menu-item key="home">Home</a-menu-item>
        <a-menu-item key="activities">Activities</a-menu-item>
        <a-menu-item key="features">Features</a-menu-item>
        <a-menu-item key="about">About</a-menu-item>
        <a-menu-item key="faq">FAQ</a-menu-item>
        <a-menu-item key="login" v-if="!authStore.isAuthenticated">Login</a-menu-item>
      </a-menu>
      <UserMenu v-if="authStore.isAuthenticated"/>
    </div>
    
    <!-- Header Navigation -->
    <div class="detail-header">
      <a-button @click="$router.go(-1)" size="large">
        <template #icon>
          <icon-left />
        </template>
        Back
      </a-button>
    </div>

    <div class="detail-content">
      <!-- Main Content -->
      <div class="main-content">
        <a-card :bordered="false" class="main-card">
          <!-- Hero Image -->
          <div class="hero-section">
            <div class="image-container">
              <img 
                v-if="activity.img" 
                :src="activity.img" 
                :alt="activity.title"
                class="hero-image"
              />
              <div v-else class="image-placeholder">
                <icon-image />
              </div>
              
              <!-- Status Badge -->
              <a-tag 
                v-if="activity.open_status" 
                :color="activity.open_status === 'Open now' ? 'green' : 'orange'"
                class="status-badge"
              >
                {{ activity.open_status }}
              </a-tag>
            </div>
            
            <!-- Title Section -->
            <div class="title-section">
              <h1 class="activity-title">{{ activity.title }}</h1>
              <p class="activity-type">{{ activity.activity_type }}</p>
              
              <!-- Rating -->
              <div class="rating-section">
                <a-rate 
                  v-if="activity.rating" 
                  :model-value="parseFloat(activity.rating)" 
                  readonly 
                  size="large"
                />
                <div class="rating-info">
                  <span class="rating-score">{{ activity.rating }}/5</span>
                  <span class="rating-count">({{ activity.reviews }} reviews)</span>
                </div>
              </div>
            </div>
          </div>
          
          <!-- Content Sections -->
          <div class="content-sections">
            <!-- Location -->
            <div class="info-section">
              <div class="section-header">
                <icon-location />
                <h3>Location</h3>
              </div>
              <p class="section-content">{{ activity.location }}</p>
              
              <!-- Map Component -->
              <div v-if="activity.latitude && activity.longitude || activity.location" class="map-section">
                <ActivityMap 
                  :latitude="activity.latitude"
                  :longitude="activity.longitude"
                  :title="activity.title"
                  :location-text="activity.location"
                  height="300px"
                />
              </div>
            </div>
            
            <!-- Price Information -->
            <div class="info-section">
              <div class="section-header">
                <icon-tag />
                <h3>Pricing</h3>
              </div>
              <div class="price-card">
                <p>{{ activity.price }}</p>
              </div>
            </div>
            
            <!-- Highlights -->
            <div v-if="activity.highlights" class="info-section">
              <div class="section-header">
                <icon-star />
                <h3>Highlights</h3>
              </div>
              <div class="highlights-card">
                <p>{{ activity.highlights }}</p>
              </div>
            </div>
          </div>
          
          <!-- Comments Section -->
          <CommentsSection 
            :activity-id="activity.id"
            :current-user="currentUser"
          />
        </a-card>
      </div>
      
      <!-- Sidebar -->
      <div class="sidebar">
        <!-- Action Buttons -->
        <a-card :bordered="false" class="actions-card">
          <div class="actions-header">
            <h3>Quick Actions</h3>
          </div>
          
          <div class="action-buttons">
            <a-button 
              type="primary" 
              size="large" 
              class="action-btn"
              @click="likeActivity"
              :loading="liking"
            >
              <template #icon>
                <icon-heart-fill v-if="isLiked" />
                <icon-heart v-else />
              </template>
              {{ isLiked ? 'Liked' : 'Like' }}
            </a-button>
            
            <a-button 
              size="large" 
              class="action-btn"
              @click="bookmarkActivity"
              :loading="bookmarking"
              :type="isBookmarked ? 'primary' : 'default'"
            >
              <template #icon>
                <icon-bookmark />
              </template>
              {{ isBookmarked ? 'Bookmarked' : 'Bookmark' }}
            </a-button>
            
            <a-button 
              size="large" 
              class="action-btn"
              @click="visitWebsite"
              v-if="activity.href"
            >
              <template #icon>
                <icon-link />
              </template>
              Visit Website
            </a-button>
          </div>
        </a-card>
        
        <!-- Similar Activities -->
        <a-card :bordered="false" class="recommendations-card" v-if="recommendations.length > 0">
          <div class="recommendations-header">
            <h3>Similar Activities</h3>
          </div>
          
          <div class="recommendations-list">
            <div 
              v-for="rec in recommendations" 
              :key="rec.id"
              class="recommendation-item"
              @click="viewActivity(rec.id)"
            >
              <div class="rec-image">
                <img 
                  v-if="rec.img" 
                  :src="rec.img" 
                  :alt="rec.title"
                />
                <div v-else class="rec-placeholder">
                  <icon-image />
                </div>
              </div>
              
              <div class="rec-content">
                <h4 class="rec-title">{{ rec.title }}</h4>
                <p class="rec-type">{{ rec.activity_type }}</p>
                <div class="rec-rating">
                  <a-rate 
                    v-if="rec.rating" 
                    :model-value="parseFloat(rec.rating)" 
                    readonly 
                    size="small"
                  />
                  <span class="rec-score">{{ rec.rating }}</span>
                </div>
              </div>
            </div>
          </div>
        </a-card>
      </div>
    </div>
  </div>
  
  <div v-else class="container mx-auto p-6">
    <a-spin size="large" />
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { 
  IconLeft, 
  IconLocation, 
  IconHeart, 
  IconHeartFill, 
  IconBookmark, 
  IconLink,
  IconImage,
  IconStar,
  IconTag
} from '@arco-design/web-vue/es/icon'
import { getActivity, getRecommendations, likeActivity as likeActivityAPI, bookmarkActivity as bookmarkActivityAPI } from '../api/activities'
import ActivityMap from '../components/map/ActivityMap.vue'
import CommentsSection from '../components/comments/CommentsSection.vue'
import { useAuthStore } from '../stores/auth'
import UserMenu from '../components/user/UserMenu.vue'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const activity = ref(null)
const recommendations = ref([])
const isLiked = ref(false)
const isBookmarked = ref(false)
const liking = ref(false)
const bookmarking = ref(false)
const currentUser = ref('')

const viewActivity = (activityId) => {
  router.push(`/activities/${activityId}`)
}

const likeActivity = async () => {
  liking.value = true
  try {
    await likeActivityAPI(activity.value.id)
    isLiked.value = !isLiked.value
  } catch (error) {
    console.error('Failed to like activity:', error)
  } finally {
    liking.value = false
  }
}

const bookmarkActivity = async () => {
  bookmarking.value = true
  try {
    await bookmarkActivityAPI(activity.value.id)
    isBookmarked.value = !isBookmarked.value
  } catch (error) {
    console.error('Failed to bookmark activity:', error)
  } finally {
    bookmarking.value = false
  }
}

const visitWebsite = () => {
  if (activity.value.href) {
    window.open(activity.value.href, '_blank')
  }
}

const fetchActivityData = async (activityId) => {
  try {
    const [activityResponse, recommendationsResponse] = await Promise.all([
      getActivity(activityId),
      getRecommendations(activityId)
    ])
    
    activity.value = activityResponse.data
    recommendations.value = recommendationsResponse.data
  } catch (error) {
    console.error('Failed to fetch activity details:', error)
    router.push('/activities')
  }
}

// Watch for route parameter changes
watch(() => route.params.id, async (newId) => {
  if (newId) {
    await fetchActivityData(newId)
  }
})

onMounted(async () => {
  const activityId = route.params.id
  
  // Get current user
  if (authStore.user) {
    currentUser.value = authStore.user.username || authStore.user.email
  }
  
  await fetchActivityData(activityId)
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
.activity-detail-container {
  background-color: #f8f9fa;
  min-height: 100vh;
  padding: 20px;
}

.detail-header {
  margin-bottom: 24px;
}

.detail-content {
  display: grid;
  grid-template-columns: 1fr 350px;
  gap: 24px;
  max-width: 1200px;
  margin: 0 auto;
}

.main-content {
  grid-column: 1;
}

.sidebar {
  grid-column: 2;
}

.main-card {
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.hero-section {
  margin-bottom: 32px;
}

.image-container {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 24px;
}

.hero-image {
  width: 100%;
  height: 400px;
  object-fit: cover;
}

.image-placeholder {
  width: 100%;
  height: 400px;
  background: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 64px;
  color: #ccc;
}

.status-badge {
  position: absolute;
  top: 16px;
  right: 16px;
  font-weight: 600;
}

.title-section {
  text-align: center;
  padding: 0 24px;
}

.activity-title {
  font-size: 32px;
  font-weight: 700;
  margin: 0 0 12px 0;
  color: #1d2129;
  line-height: 1.2;
}

.activity-type {
  font-size: 18px;
  color: #86909c;
  margin: 0 0 24px 0;
}

.rating-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.rating-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.rating-score {
  font-size: 18px;
  font-weight: 600;
  color: #1d2129;
}

.rating-count {
  font-size: 14px;
  color: #86909c;
}

.content-sections {
  display: flex;
  flex-direction: column;
  gap: 24px;
  padding: 0 24px;
}

.info-section {
  padding: 20px;
  background: white;
  border-radius: 12px;
  border: 1px solid #e5e6eb;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.section-header h3 {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
  color: #1d2129;
}

.section-header .arco-icon {
  font-size: 20px;
  color: #3b82f6;
}

.section-content {
  font-size: 15px;
  line-height: 1.6;
  color: #4e5969;
  margin: 0;
}

.price-card, .highlights-card {
  background: #f7f8fa;
  padding: 16px;
  border-radius: 8px;
  border-left: 4px solid #3b82f6;
}

.price-card p, .highlights-card p {
  margin: 0;
  font-size: 15px;
  line-height: 1.6;
  color: #4e5969;
}

.map-section {
  margin-top: 16px;
}

/* Sidebar Styles */
.actions-card, .recommendations-card {
  border-radius: 16px;
  margin-bottom: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.actions-header, .recommendations-header {
  padding: 0 0 16px 0;
  border-bottom: 1px solid #e5e6eb;
  margin-bottom: 20px;
}

.actions-header h3, .recommendations-header h3 {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
  color: #1d2129;
}

.action-buttons {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.action-btn {
  width: 100%;
  height: 48px;
  border-radius: 8px;
  font-weight: 500;
}

.recommendations-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.recommendation-item {
  display: flex;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  border: 1px solid #e5e6eb;
}

.recommendation-item:hover {
  background: #f7f8fa;
  border-color: #3b82f6;
}

.rec-image {
  width: 60px;
  height: 60px;
  border-radius: 6px;
  overflow: hidden;
  flex-shrink: 0;
}

.rec-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.rec-placeholder {
  width: 100%;
  height: 100%;
  background: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ccc;
  font-size: 20px;
}

.rec-content {
  flex: 1;
  min-width: 0;
}

.rec-title {
  font-size: 14px;
  font-weight: 600;
  margin: 0 0 4px 0;
  color: #1d2129;
  line-height: 1.3;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.rec-type {
  font-size: 12px;
  color: #86909c;
  margin: 0 0 8px 0;
  line-height: 1.2;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.rec-rating {
  display: flex;
  align-items: center;
  gap: 6px;
}

.rec-score {
  font-size: 12px;
  color: #86909c;
}

/* Responsive Design */
@media (max-width: 1024px) {
  .detail-content {
    grid-template-columns: 1fr;
    gap: 20px;
  }
  
  .sidebar {
    grid-column: 1;
    order: -1;
  }
  
  .main-content {
    grid-column: 1;
  }
}

@media (max-width: 768px) {
  .activity-detail-container {
    padding: 16px;
  }
  
  .activity-title {
    font-size: 24px;
  }
  
  .hero-image, .image-placeholder {
    height: 250px;
  }
  
  .title-section, .content-sections {
    padding: 0 16px;
  }
  
  .detail-content {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
}
</style>