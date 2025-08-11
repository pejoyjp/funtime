<template>
  <div class="activities-map-container">
    <div class="map-header">
      <h1>Activities Map</h1>
      <div class="header-actions">
        <a-button @click="$router.push('/activities')" type="outline">
          <template #icon>
            <icon-list />
          </template>
          List View
        </a-button>
        <a-button @click="fetchActivities" :loading="loading">
          <template #icon>
            <icon-refresh />
          </template>
          Refresh
        </a-button>
      </div>
    </div>

    <!-- Filters -->
    <div class="filters-section">
      <div class="filter-group">
        <a-select 
          v-model="selectedType" 
          placeholder="Activity Type"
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
      </div>
      
      <div class="filter-group">
        <a-select 
          v-model="selectedRating" 
          placeholder="Min Rating"
          allow-clear
          @change="filterActivities"
        >
          <a-option value="4">4+ Stars</a-option>
          <a-option value="3">3+ Stars</a-option>
          <a-option value="2">2+ Stars</a-option>
        </a-select>
      </div>
      
      <div class="filter-group">
        <a-input 
          v-model="searchQuery" 
          placeholder="Search activities..."
          allow-clear
          @input="filterActivities"
        >
          <template #prefix>
            <icon-search />
          </template>
        </a-input>
      </div>
    </div>

    <!-- Map and Activity List -->
    <div class="map-content">
      <div class="map-panel">
        <ActivityMap 
          :activities="filteredActivities"
          title="Activity Locations"
          height="calc(100vh - 200px)"
          :show-fullscreen-btn="true"
        />
      </div>
      
      <div class="activities-panel">
        <div class="activities-header">
          <h3>Activities ({{ filteredActivities.length }})</h3>
        </div>
        
        <div class="activities-list">
          <div v-if="loading" class="loading-container">
            <a-spin size="large" />
          </div>
          
          <div v-else-if="filteredActivities.length === 0" class="empty-state">
            <icon-empty />
            <p>No activities found matching your filters</p>
          </div>
          
          <div v-else class="activity-items">
            <div 
              v-for="activity in filteredActivities" 
              :key="activity.id"
              class="activity-item"
              @click="viewActivity(activity.id)"
            >
              <div class="activity-image">
                <img 
                  v-if="activity.img" 
                  :src="activity.img" 
                  :alt="activity.title"
                />
                <div v-else class="image-placeholder">
                  <icon-image />
                </div>
              </div>
              
              <div class="activity-content">
                <h4 class="activity-title">{{ activity.title }}</h4>
                <p class="activity-type">{{ activity.activity_type }}</p>
                <p class="activity-location">
                  <icon-location />
                  {{ activity.location }}
                </p>
                
                <!-- Highlights -->
                <div v-if="activity.highlights" class="activity-highlights">
                  <p class="highlights-text">{{ activity.highlights }}</p>
                </div>
                
                <div class="activity-meta">
                  <div v-if="activity.rating" class="rating">
                    <a-rate 
                      :model-value="parseFloat(activity.rating)" 
                      readonly 
                      size="small"
                    />
                    <span>{{ activity.rating }}</span>
                  </div>
                  <div class="price">{{ activity.price }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { 
  IconList, 
  IconRefresh, 
  IconSearch, 
  IconLocation, 
  IconImage,
  IconEmpty
} from '@arco-design/web-vue/es/icon'
import { getActivities } from '../api/activities'
import ActivityMap from '../components/map/ActivityMap.vue'

const router = useRouter()

const activities = ref([])
const loading = ref(true)
const selectedType = ref('')
const selectedRating = ref('')
const searchQuery = ref('')

const activityTypes = computed(() => {
  const types = new Set()
  activities.value.forEach(activity => {
    const activityTypes = activity.activity_type.split('•')
    activityTypes.forEach(type => types.add(type.trim()))
  })
  return Array.from(types).sort()
})

const filteredActivities = computed(() => {
  let filtered = activities.value.filter(activity => 
    activity.latitude && activity.longitude
  )
  
  if (selectedType.value) {
    filtered = filtered.filter(activity => 
      activity.activity_type.includes(selectedType.value)
    )
  }
  
  if (selectedRating.value) {
    filtered = filtered.filter(activity => 
      activity.rating && parseFloat(activity.rating) >= parseFloat(selectedRating.value)
    )
  }
  
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(activity => 
      activity.title.toLowerCase().includes(query) ||
      activity.location.toLowerCase().includes(query) ||
      activity.activity_type.toLowerCase().includes(query)
    )
  }
  
  return filtered
})

const fetchActivities = async () => {
  loading.value = true
  try {
    const response = await getActivities()
    activities.value = response.data || []
  } catch (error) {
    console.error('Failed to fetch activities:', error)
  } finally {
    loading.value = false
  }
}

const filterActivities = () => {
  // Filtering is handled by computed property
}

const viewActivity = (activityId) => {
  router.push(`/activities/${activityId}`)
}

onMounted(() => {
  fetchActivities()
})
</script>

<style scoped>
.activities-map-container {
  min-height: 100vh;
  background: #f8f9fa;
}

.map-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: white;
  border-bottom: 1px solid #e5e6eb;
}

.map-header h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  color: #1d2129;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.filters-section {
  display: flex;
  gap: 16px;
  padding: 16px 20px;
  background: white;
  border-bottom: 1px solid #e5e6eb;
}

.filter-group {
  flex: 1;
  max-width: 200px;
}

.map-content {
  display: grid;
  grid-template-columns: 1fr 400px;
  height: calc(100vh - 140px);
}

.map-panel {
  grid-column: 1;
  border-right: 1px solid #e5e6eb;
}

.activities-panel {
  grid-column: 2;
  background: white;
  display: flex;
  flex-direction: column;
}

.activities-header {
  padding: 16px 20px;
  border-bottom: 1px solid #e5e6eb;
}

.activities-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #1d2129;
}

.activities-list {
  flex: 1;
  overflow-y: auto;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 200px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 200px;
  color: #86909c;
}

.empty-state .arco-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.activity-items {
  padding: 16px;
}

.activity-item {
  display: flex;
  gap: 12px;
  padding: 16px;
  margin-bottom: 12px;
  background: white;
  border-radius: 8px;
  border: 1px solid #e5e6eb;
  cursor: pointer;
  transition: all 0.2s;
}

.activity-item:hover {
  border-color: #3b82f6;
  box-shadow: 0 2px 8px rgba(59, 130, 246, 0.1);
}

.activity-image {
  width: 80px;
  height: 80px;
  border-radius: 6px;
  overflow: hidden;
  flex-shrink: 0;
}

.activity-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.image-placeholder {
  width: 100%;
  height: 100%;
  background: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ccc;
  font-size: 24px;
}

.activity-content {
  flex: 1;
  min-width: 0;
}

.activity-title {
  font-size: 14px;
  font-weight: 600;
  margin: 0 0 4px 0;
  color: #1d2129;
  line-height: 1.3;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.activity-type {
  font-size: 12px;
  color: #86909c;
  margin: 0 0 6px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.activity-location {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #4e5969;
  margin: 0 0 8px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.activity-location .arco-icon {
  flex-shrink: 0;
}

.activity-highlights {
  margin-bottom: 8px;
}

.highlights-text {
  font-size: 11px;
  color: #4e5969;
  margin: 0;
  line-height: 1.3;
  font-style: italic;
  background-color: #f7f8fa;
  padding: 6px 8px;
  border-radius: 4px;
  border-left: 2px solid #165dff;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.activity-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.rating {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #86909c;
}

.price {
  font-size: 12px;
  color: #1d2129;
  font-weight: 500;
}

@media (max-width: 1024px) {
  .map-content {
    grid-template-columns: 1fr;
    grid-template-rows: 1fr 400px;
  }
  
  .map-panel {
    grid-column: 1;
    grid-row: 1;
    border-right: none;
    border-bottom: 1px solid #e5e6eb;
  }
  
  .activities-panel {
    grid-column: 1;
    grid-row: 2;
  }
}

@media (max-width: 768px) {
  .map-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .filters-section {
    flex-direction: column;
    gap: 12px;
  }
  
  .filter-group {
    max-width: none;
  }
  
  .map-content {
    grid-template-rows: 300px 1fr;
  }
}
</style>