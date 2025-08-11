<template>
  <div style="padding: 32px; max-width: 1200px; margin: 0 auto;">
    <!-- Navigation Bar -->
    <div style="display: flex; margin-bottom: 20px;">
      <a-menu mode="horizontal" theme="light" selected-keys="['profile']" @menu-item-click="handleMenuClick">
        <a-menu-item key="home">Home</a-menu-item>
        <a-menu-item key="activities">Activities</a-menu-item>
        <a-menu-item key="features">Features</a-menu-item>
        <a-menu-item key="about">About</a-menu-item>
        <a-menu-item key="faq">FAQ</a-menu-item>
        <a-menu-item key="login" v-if="!authStore.isAuthenticated">Login</a-menu-item>
      </a-menu>
      <UserMenu v-if="authStore.isAuthenticated"/>
    </div>
    
    <div class="profile-container">
    
    <div class="profile-header">
      <h1>My Profile</h1>
    </div>

    <div class="profile-content">
      <!-- Profile Info Card -->
      <div class="profile-main">
        <a-card title="Profile Information" :bordered="false">
          <div class="profile-avatar-section">
            <a-avatar :size="120" class="profile-avatar">
              {{ userInitials }}
            </a-avatar>
            <div class="profile-basics">
              <h2>{{ profile.username }}</h2>
              <p class="email">{{ profile.email }}</p>
              
              <!-- Status Section -->
              <div class="status-section">
                <div class="status-display">
                  <a-tag 
                    :color="getStatusColor(profile.status)"
                    class="status-tag"
                  >
                    {{ getStatusText(profile.status) }}
                  </a-tag>
                  <span v-if="profile.status_message" class="status-message">
                    {{ profile.status_message }}
                  </span>
                </div>
                <a-button size="small" @click="showStatusModal = true">
                  Edit Status
                </a-button>
              </div>
            </div>
          </div>

          <!-- Edit Profile Form -->
          <div class="profile-form">
            <a-form :model="profileForm" layout="vertical">
              <a-row :gutter="16">
                <a-col :span="12">
                  <a-form-item label="Age">
                    <a-input-number 
                      v-model="profileForm.age"
                      :min="13"
                      :max="120"
                      style="width: 100%"
                    />
                  </a-form-item>
                </a-col>
                <a-col :span="12">
                  <a-form-item label="Location">
                    <a-input v-model="profileForm.location" />
                  </a-form-item>
                </a-col>
              </a-row>
              
              <a-form-item label="Bio">
                <a-textarea 
                  v-model="profileForm.bio"
                  placeholder="Tell us about yourself..."
                  :max-length="500"
                  show-word-limit
                  :auto-size="{ minRows: 3, maxRows: 6 }"
                />
              </a-form-item>
              
              <a-form-item label="Interests">
                <a-textarea 
                  v-model="profileForm.interests"
                  placeholder="What are you interested in?"
                  :max-length="200"
                  show-word-limit
                  :auto-size="{ minRows: 2, maxRows: 4 }"
                />
              </a-form-item>
              
              <a-form-item label="Profile Settings">
                <a-checkbox v-model="profileForm.is_profile_public">
                  Make my profile public
                </a-checkbox>
              </a-form-item>
              
              <div class="form-actions">
                <a-button 
                  type="primary" 
                  @click="updateProfile"
                  :loading="updating"
                >
                  Save Changes
                </a-button>
              </div>
            </a-form>
          </div>
        </a-card>
      </div>

      <!-- Activity History -->
      <div class="profile-sidebar">
        <a-card title="Activity History" :bordered="false">
          <div class="activity-stats">
            <div class="stat-item">
              <div class="stat-number">{{ profile.liked_activities?.length || 0 }}</div>
              <div class="stat-label">Liked Activities</div>
            </div>
            <div class="stat-item">
              <div class="stat-number">{{ profile.bookmarked_activities?.length || 0 }}</div>
              <div class="stat-label">Bookmarked</div>
            </div>
          </div>
          
          <!-- Recent Activities -->
          <div class="recent-activities">
            <h4>Recent Likes</h4>
            <div v-if="profile.liked_activities?.length" class="activity-list">
              <div 
                v-for="activity in profile.liked_activities.slice(0, 5)"
                :key="activity.id"
                class="activity-item"
                @click="viewActivity(activity.id)"
              >
                <span class="activity-title">{{ activity.title }}</span>
                <icon-arrow-right />
              </div>
            </div>
            <div v-else class="empty-state">
              <p>No liked activities yet</p>
            </div>
          </div>
          
          <div class="recent-activities">
            <h4>Bookmarked</h4>
            <div v-if="profile.bookmarked_activities?.length" class="activity-list">
              <div 
                v-for="activity in profile.bookmarked_activities.slice(0, 5)"
                :key="activity.id"
                class="activity-item"
                @click="viewActivity(activity.id)"
              >
                <span class="activity-title">{{ activity.title }}</span>
                <icon-arrow-right />
              </div>
            </div>
            <div v-else class="empty-state">
              <p>No bookmarked activities yet</p>
            </div>
          </div>
        </a-card>
      </div>
    </div>

    <!-- Status Modal -->
    <a-modal 
      v-model:visible="showStatusModal"
      title="Update Status"
      ok-text="Update"
      @ok="updateStatus"
      :confirm-loading="updatingStatus"
    >
      <div class="status-form">
        <a-form-item label="Status">
          <a-select v-model="statusForm.status">
            <a-option value="active">
              <span class="status-option">
                <a-tag color="green">Active</a-tag>
              </span>
            </a-option>
            <a-option value="away">
              <span class="status-option">
                <a-tag color="orange">Away</a-tag>
              </span>
            </a-option>
            <a-option value="busy">
              <span class="status-option">
                <a-tag color="red">Busy</a-tag>
              </span>
            </a-option>
            <a-option value="offline">
              <span class="status-option">
                <a-tag color="gray">Offline</a-tag>
              </span>
            </a-option>
          </a-select>
        </a-form-item>
        
        <a-form-item label="Status Message">
          <a-input 
            v-model="statusForm.status_message"
            placeholder="What's your status?"
            :max-length="100"
          />
        </a-form-item>
      </div>
    </a-modal>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { IconArrowRight } from '@arco-design/web-vue/es/icon'
import { Message } from '@arco-design/web-vue'
import { getUserProfile, updateUserProfile, getUserStatus, updateUserStatus } from '../api/users'
import { useAuthStore } from '../stores/auth'
import UserMenu from '../components/user/UserMenu.vue'

const router = useRouter()
const authStore = useAuthStore()

const profile = ref({})
const profileForm = ref({})
const statusForm = ref({
  status: 'active',
  status_message: ''
})
const loading = ref(true)
const updating = ref(false)
const showStatusModal = ref(false)
const updatingStatus = ref(false)

const userInitials = computed(() => {
  if (profile.value.username) {
    return profile.value.username.substring(0, 2).toUpperCase()
  }
  return 'U'
})

const getStatusColor = (status) => {
  const colors = {
    active: 'green',
    away: 'orange',
    busy: 'red',
    offline: 'gray'
  }
  return colors[status] || 'gray'
}

const getStatusText = (status) => {
  const texts = {
    active: 'Active',
    away: 'Away',
    busy: 'Busy',
    offline: 'Offline'
  }
  return texts[status] || 'Unknown'
}

const fetchProfile = async () => {
  loading.value = true
  try {
    const response = await getUserProfile()
    profile.value = response.data
    
    // Initialize form with current profile data
    profileForm.value = {
      age: profile.value.age,
      location: profile.value.location,
      bio: profile.value.bio,
      interests: profile.value.interests,
      is_profile_public: profile.value.is_profile_public
    }
    
    // Initialize status form
    statusForm.value = {
      status: profile.value.status || 'active',
      status_message: profile.value.status_message || ''
    }
    
  } catch (error) {
    console.error('Failed to fetch profile:', error)
    Message.error('Failed to load profile')
  } finally {
    loading.value = false
  }
}

const updateProfile = async () => {
  updating.value = true
  try {
    const response = await updateUserProfile(profileForm.value)
    profile.value = { ...profile.value, ...response.data.user }
    Message.success('Profile updated successfully!')
  } catch (error) {
    console.error('Failed to update profile:', error)
    Message.error('Failed to update profile')
  } finally {
    updating.value = false
  }
}

const updateStatus = async () => {
  updatingStatus.value = true
  try {
    await updateUserStatus(statusForm.value)
    profile.value.status = statusForm.value.status
    profile.value.status_message = statusForm.value.status_message
    showStatusModal.value = false
    Message.success('Status updated successfully!')
  } catch (error) {
    console.error('Failed to update status:', error)
    Message.error('Failed to update status')
  } finally {
    updatingStatus.value = false
  }
}

const viewActivity = (activityId) => {
  router.push(`/activities/${activityId}`)
}

onMounted(() => {
  fetchProfile()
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
.profile-container {
  min-height: 100vh;
  background: #f8f9fa;
  padding: 20px;
}

.profile-header {
  margin-bottom: 24px;
}

.profile-header h1 {
  margin: 0;
  font-size: 28px;
  font-weight: 600;
  color: #1d2129;
}

.profile-content {
  display: grid;
  grid-template-columns: 1fr 350px;
  gap: 24px;
  max-width: 1200px;
  margin: 0 auto;
}

.profile-main {
  grid-column: 1;
}

.profile-sidebar {
  grid-column: 2;
}

.profile-avatar-section {
  display: flex;
  gap: 24px;
  align-items: center;
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 1px solid #e5e6eb;
}

.profile-avatar {
  flex-shrink: 0;
  font-size: 48px;
  font-weight: 600;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  color: white;
}

.profile-basics h2 {
  margin: 0 0 4px 0;
  font-size: 24px;
  font-weight: 600;
  color: #1d2129;
}

.email {
  margin: 0 0 16px 0;
  color: #86909c;
  font-size: 14px;
}

.status-section {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.status-display {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-tag {
  font-weight: 500;
}

.status-message {
  font-size: 14px;
  color: #4e5969;
  font-style: italic;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 24px;
}

.activity-stats {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 32px;
}

.stat-item {
  text-align: center;
  padding: 16px;
  background: #f7f8fa;
  border-radius: 8px;
}

.stat-number {
  font-size: 24px;
  font-weight: 600;
  color: #1d2129;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 12px;
  color: #86909c;
  text-transform: uppercase;
  font-weight: 500;
}

.recent-activities {
  margin-bottom: 24px;
}

.recent-activities h4 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1d2129;
}

.activity-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.activity-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 12px;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.2s;
}

.activity-item:hover {
  background: #f7f8fa;
}

.activity-title {
  font-size: 14px;
  color: #4e5969;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.activity-item .arco-icon {
  color: #86909c;
  font-size: 12px;
}

.empty-state {
  text-align: center;
  padding: 16px;
  color: #86909c;
  font-size: 14px;
}

.empty-state p {
  margin: 0;
}

.status-form {
  margin-top: 16px;
}

.status-option {
  display: flex;
  align-items: center;
}

@media (max-width: 1024px) {
  .profile-content {
    grid-template-columns: 1fr;
  }
  
  .profile-sidebar {
    grid-column: 1;
  }
}

@media (max-width: 768px) {
  .profile-container {
    padding: 16px;
  }
  
  .profile-avatar-section {
    flex-direction: column;
    text-align: center;
  }
  
  .status-section {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .activity-stats {
    grid-template-columns: 1fr;
  }
}
</style>