<template>
  <div style="padding: 32px; max-width: 1200px; margin: 0 auto;">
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
    
    <div class="activities-container">
    
    <!-- Header Section -->
    <div class="header-section">
      <a-card :bordered="false" class="header-card">
        <div class="flex justify-between items-center">
          <div>
            <h1 class="page-title">Activities in Cardiff</h1>
            <p class="page-subtitle">Discover amazing activities and experiences</p>
          </div>
          <div class="header-actions">
            <a-button @click="$router.push('/activities-map')" type="outline">
              <template #icon><icon-location /></template>
              Map View
            </a-button>
            <a-button type="primary" @click="viewRecommendations">
              <template #icon><icon-fire /></template>
              My Recommendations
            </a-button>
          </div>
        </div>
      </a-card>
    </div>

    <!-- Filters Section -->
    <div class="filters-section">
      <a-card :bordered="false">
        <div class="flex flex-wrap gap-4 items-center">
          <a-select 
            v-model="selectedType" 
            placeholder="Activity Type"
            style="width: 200px"
            allow-clear
            @change="filterActivities"
          >
            <a-option 
              v-for="type in activityTypes" 
              :key="type" 
              :value="type"
            >
              {{ type }}
            </a-option>
          </a-select>
          
          <a-select 
            v-model="selectedRating" 
            placeholder="Min Rating"
            style="width: 150px"
            allow-clear
            @change="filterActivities"
          >
            <a-option :value="4.5">4.5+ Stars</a-option>
            <a-option :value="4.0">4.0+ Stars</a-option>
            <a-option :value="3.5">3.5+ Stars</a-option>
          </a-select>
          
          <a-input-search
            v-model="searchQuery"
            placeholder="Search activities..."
            style="width: 300px"
            @search="filterActivities"
            @input="filterActivities"
          />
        </div>
      </a-card>
    </div>

    <!-- Activities Grid -->
    <div class="activities-grid">
      <div class="grid-container">
        <a-card 
          v-for="activity in filteredActivities" 
          :key="activity.id" 
          hoverable
          class="activity-card"
          :body-style="{ padding: '0' }"
        >
          <!-- Image Section -->
          <div class="activity-image" @click="viewActivity(activity.id)">
            <img 
              v-if="activity.img" 
              :src="activity.img" 
              :alt="activity.title"
              class="image"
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
          
          <!-- Content Section -->
          <div class="activity-content">
            <div class="activity-header" @click="viewActivity(activity.id)">
              <h3 class="activity-title">{{ activity.title }}</h3>
              <p class="activity-type">{{ activity.activity_type }}</p>
            </div>
            
            <!-- Rating -->
            <div class="activity-rating">
              <a-rate 
                v-if="activity.rating" 
                :model-value="parseFloat(activity.rating)" 
                readonly 
                size="small"
              />
              <span class="rating-text">
                {{ activity.rating }} ({{ activity.reviews }} reviews)
              </span>
            </div>
            
            <!-- Location -->
            <div class="activity-location">
              <icon-location />
              <span>{{ formatLocation(activity.location) }}</span>
            </div>
            
            <!-- Highlights -->
            <div v-if="activity.highlights" class="activity-highlights">
              <p class="highlights-text">{{ activity.highlights }}</p>
            </div>
            
            <!-- Actions -->
            <div class="activity-actions">
              <a-button size="small" @click="viewActivity(activity.id)">
                View Details
              </a-button>
              <div class="action-buttons">
                <a-button 
                  size="small" 
                  shape="circle"
                  @click="likeActivity(activity.id)"
                >
                  <template #icon><icon-heart /></template>
                </a-button>
                <a-button 
                  size="small" 
                  shape="circle"
                  @click="bookmarkActivity(activity.id)"
                >
                  <template #icon><icon-bookmark /></template>
                </a-button>
              </div>
            </div>
          </div>
        </a-card>
      </div>
      
      <!-- Empty State -->
      <a-empty 
        v-if="filteredActivities.length === 0 && !loading" 
        description="No activities found"
        class="empty-state"
      >
        <a-button @click="clearFilters">Clear Filters</a-button>
      </a-empty>
      
      <!-- Loading State -->
      <div v-if="loading" class="loading-state">
        <a-spin size="large" />
        <p>Loading activities...</p>
      </div>
    </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { 
  IconFire, 
  IconLocation, 
  IconHeart, 
  IconBookmark, 
  IconImage 
} from '@arco-design/web-vue/es/icon'
import { getActivities, likeActivity as likeActivityAPI, bookmarkActivity as bookmarkActivityAPI } from '../api/activities'
import { useAuthStore } from '../stores/auth'
import UserMenu from '../components/user/UserMenu.vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const activities = ref([])
const loading = ref(true)
const selectedType = ref(null)
const selectedRating = ref(null)
const searchQuery = ref('')

const activityTypes = computed(() => {
  const types = new Set()
  activities.value.forEach(activity => {
    if (activity.activity_type) {
      // Split by common separators and clean
      const activityTypes = activity.activity_type.split(/[•&,;]+/)
      activityTypes.forEach(type => {
        if (type.trim()) {
          types.add(type.trim())
        }
      })
    }
  })
  return Array.from(types).sort()
})

const filteredActivities = computed(() => {
  let filtered = activities.value

  // Filter by type
  if (selectedType.value) {
    filtered = filtered.filter(activity => 
      activity.activity_type && activity.activity_type.includes(selectedType.value)
    )
  }

  // Filter by rating
  if (selectedRating.value) {
    filtered = filtered.filter(activity => 
      activity.rating && parseFloat(activity.rating) >= selectedRating.value
    )
  }

  // Filter by search query
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(activity =>
      activity.title.toLowerCase().includes(query) ||
      activity.activity_type.toLowerCase().includes(query) ||
      activity.location.toLowerCase().includes(query)
    )
  }

  return filtered
})

const viewActivity = (activityId) => {
  router.push(`/activities/${activityId}`)
}

const viewRecommendations = () => {
  router.push('/recommendations')
}

const likeActivity = async (activityId) => {
  try {
    await likeActivityAPI(activityId)
  } catch (error) {
    console.error('Failed to like activity:', error)
  }
}

const bookmarkActivity = async (activityId) => {
  try {
    await bookmarkActivityAPI(activityId)
  } catch (error) {
    console.error('Failed to bookmark activity:', error)
  }
}

const formatLocation = (location) => {
  if (location.length > 60) {
    return location.substring(0, 60) + '...'
  }
  return location
}

const filterActivities = () => {
  // Filtering is handled by computed property
}

const clearFilters = () => {
  selectedType.value = null
  selectedRating.value = null
  searchQuery.value = ''
}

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

onMounted(async () => {
  try {
    const response = await getActivities()
    activities.value = response.data
    
    // Handle URL parameters
    if (route.query && route.query.search) {
      searchQuery.value = route.query.search
    }
    if (route.query && route.query.type) {
      selectedType.value = route.query.type
    }
  } catch (error) {
    console.error('Failed to fetch activities:', error)
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.activities-container {
  padding: 20px;
  background-color: #f5f5f5;
  min-height: 100vh;
}

.header-section {
  margin-bottom: 20px;
}

.header-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.page-title {
  font-size: 28px;
  font-weight: bold;
  margin: 0;
  color: white;
}

.page-subtitle {
  font-size: 16px;
  margin: 8px 0 0 0;
  opacity: 0.9;
  color: white;
}

.filters-section {
  margin-bottom: 24px;
}

.activities-grid {
  margin-bottom: 40px;
}

.grid-container {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.activity-card {
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s ease;
  height: fit-content;
}

.activity-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
}

.activity-image {
  position: relative;
  height: 200px;
  cursor: pointer;
}

.image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.image-placeholder {
  width: 100%;
  height: 100%;
  background-color: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 48px;
  color: #ccc;
}

.status-badge {
  position: absolute;
  top: 12px;
  right: 12px;
  font-weight: 500;
}

.activity-content {
  padding: 16px;
}

.activity-header {
  cursor: pointer;
  margin-bottom: 12px;
}

.activity-title {
  font-size: 18px;
  font-weight: 600;
  margin: 0 0 4px 0;
  line-height: 1.3;
  color: #1d2129;
}

.activity-type {
  font-size: 14px;
  color: #86909c;
  margin: 0;
}

.activity-rating {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.rating-text {
  font-size: 13px;
  color: #86909c;
}

.activity-location {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 12px;
  font-size: 13px;
  color: #86909c;
}

.activity-highlights {
  margin-bottom: 16px;
}

.highlights-text {
  font-size: 13px;
  color: #4e5969;
  margin: 0;
  line-height: 1.4;
  font-style: italic;
  background-color: #f7f8fa;
  padding: 8px 12px;
  border-radius: 6px;
  border-left: 3px solid #165dff;
}

.activity-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.empty-state, .loading-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 60px 20px;
}

.loading-state p {
  margin-top: 16px;
  color: #86909c;
}

@media (max-width: 768px) {
  .activities-container {
    padding: 16px;
  }
  
  .grid-container {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .page-title {
    font-size: 24px;
  }
  
  .filters-section .flex {
    flex-direction: column;
    align-items: stretch;
  }
  
  .filters-section .a-select,
  .filters-section .a-input-search {
    width: 100% !important;
  }
}
</style>