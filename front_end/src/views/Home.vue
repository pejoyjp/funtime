<template>
  <div  style="padding: 32px; max-width: 1200px; margin: 0 auto;">
    <div style="display: flex;">
      <a-menu mode="horizontal" theme="light" selected-keys="[selectedMenu]" @menu-item-click="handleMenuClick">
        <a-menu-item key="home">Home</a-menu-item>
        <a-menu-item key="activities">Activities</a-menu-item>
        <a-menu-item key="features">Features</a-menu-item>
        <a-menu-item key="about">About</a-menu-item>
        <a-menu-item key="faq">FAQ</a-menu-item>
        <a-menu-item key="login">Login</a-menu-item>
      </a-menu>


      <UserMenu/>
    </div>
   


    <a-card class="hero" 
            bordered={false} 
            style=" background: linear-gradient(to right, #4f46e5, #3b82f6); 
                    color: white; 
                    padding: 40px; 
                    text-align: center; 
                    margin-bottom: 48px;"
  >
      <div class="hero-content">
        <h1 class="hero-title" style="font-size: 36px; font-weight: bold; color: white;">Welcome to FunTime!</h1>
        <p class="hero-subtitle" style="font-size: 18px; margin: 12px 0; color: white;">
          Discover and explore engaging extra-curricular activities in Cardiff tailored to your interests.
        </p>
        <a-input-search
          v-model="searchQuery"
          placeholder="Search for activities (e.g., escape games, climbing...)"
          enter-button="Search"
          size="large"
          style="max-width: 600px; margin-top: 20px"
          @search="handleSearch"
        />
      </div>
    </a-card>

    <!-- Core Features -->
    <div id="features" class="section" style="margin-bottom: 64px;">
      <a-typography-title :level="2" class="section-title" style="margin-bottom: 24px; text-align: center;">What FunTime Offers</a-typography-title>
      <a-grid :cols="3" :colGap="24" :rowGap="24">
        <a-grid-item v-for="(feature, index) in features" :key="index">
          <a-card :title="feature.title" :bordered="false">
            <component :is="feature.icon" size="32" style="margin-bottom: 12px" />
            <p>{{ feature.description }}</p>
          </a-card>
        </a-grid-item>
      </a-grid>
    </div>

    <!-- Explore Activities CTA -->
    <div class="section explore-cta" style="text-align: center; margin-top: 48px; margin-bottom: 64px;">
      <a-typography-title :level="3">Ready to get personalized recommendations?</a-typography-title>
      <p style="color: #86909c; margin-bottom: 24px;">Complete our quick questionnaire to get activities tailored just for you!</p>
      <a-space>
        <a-button type="primary" size="large" @click="$router.push('/questionnaire')">Take the Survey Now</a-button>
        <a-button size="large" @click="$router.push('/activities')">Browse All Activities</a-button>
      </a-space>
    </div>

    <!-- Category Navigation -->
    <div class="section" style="margin-bottom: 64px;">
      <a-typography-title :level="2">Browse by Category</a-typography-title>
      <a-space wrap style="margin-top: 16px;">
        <a-tag 
          size="large" 
          v-for="cat in categories" 
          :key="cat" 
          color="arcoblue"
          style="cursor: pointer; margin-bottom: 8px;"
          @click="searchByCategory(cat)"
        >
          {{ cat }}
        </a-tag>
      </a-space>
    </div>

    <!-- Recommended Activities -->
    <div class="section" style="margin-bottom: 64px;" v-if="recommendations.length > 0">
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
        <a-typography-title :level="2">Recommended for You</a-typography-title>
        <a-button type="text" @click="$router.push('/recommendations')">
          See All Recommendations
          <template #icon>
            <icon-arrow-right />
          </template>
        </a-button>
      </div>
      <a-grid :cols="3" :colGap="24" :rowGap="24">
        <a-grid-item v-for="activity in recommendations.slice(0, 6)" :key="activity.id">
          <a-card :hoverable="true" class="recommendation-card">
            <template #cover>
              <div class="recommendation-image">
                <img 
                  v-if="activity.img" 
                  :src="activity.img" 
                  :alt="activity.title"
                  style="width: 100%; height: 180px; object-fit: cover" 
                />
                <div v-else class="image-placeholder" style="width: 100%; height: 180px; background: #f0f0f0; display: flex; align-items: center; justify-content: center;">
                  <icon-image style="font-size: 48px; color: #ccc;" />
                </div>
                <div class="recommendation-badge">
                  <icon-fire style="margin-right: 4px;" />
                  Recommended
                </div>
              </div>
            </template>
            
            <div class="recommendation-content">
              <h3 class="recommendation-title">{{ activity.title }}</h3>
              <p class="recommendation-type">{{ activity.activity_type }}</p>
              
              <div class="recommendation-rating">
                <a-rate 
                  v-if="activity.rating" 
                  :model-value="parseFloat(activity.rating)" 
                  readonly 
                  size="small"
                />
                <span class="rating-text">{{ activity.rating }} ({{ activity.reviews }})</span>
              </div>
              
              <div class="recommendation-location">
                <icon-location />
                <span>{{ formatLocation(activity.location) }}</span>
              </div>
              
              <div class="recommendation-actions">
                <a-button type="primary" size="small" @click="viewActivity(activity.id)">
                  View Details
                </a-button>
                <a-button size="small" @click="likeActivity(activity.id)">
                  <template #icon><icon-heart /></template>
                </a-button>
              </div>
            </div>
          </a-card>
        </a-grid-item>
      </a-grid>
    </div>

    <!-- Popular Activities (if no recommendations) -->
    <div class="section" style="margin-bottom: 64px;" v-if="recommendations.length === 0">
      <a-typography-title :level="2">Popular Activities in Cardiff</a-typography-title>
      <a-grid :cols="3" :colGap="24" :rowGap="24">
        <a-grid-item v-for="activity in popularActivities.slice(0, 6)" :key="activity.id">
          <a-card :hoverable="true">
            <template #cover>
              <img 
                v-if="activity.img" 
                :src="activity.img" 
                :alt="activity.title"
                style="width: 100%; height: 180px; object-fit: cover" 
              />
              <div v-else class="image-placeholder" style="width: 100%; height: 180px; background: #f0f0f0; display: flex; align-items: center; justify-content: center;">
                <icon-image style="font-size: 48px; color: #ccc;" />
              </div>
            </template>
            <div style="padding: 16px;">
              <h3 style="margin: 0 0 8px 0; font-size: 16px; font-weight: 600;">{{ activity.title }}</h3>
              <p style="margin: 0 0 12px 0; color: #86909c; font-size: 14px;">{{ activity.activity_type }}</p>
              <a-button type="text" size="small" @click="viewActivity(activity.id)">View Details</a-button>
            </div>
          </a-card>
        </a-grid-item>
      </a-grid>
    </div>

    <!-- Testimonials -->
    <div id="about" class="section" style="margin-bottom: 64px;">
      <a-typography-title :level="2">What Users Say</a-typography-title>
      <a-comment v-for="(comment, i) in testimonials" :key="i" :author="comment.author" :content="comment.content" />
    </div>

    <!-- FAQ -->
    <div id="faq" style="margin-bottom: 64px;">
      <a-typography-title :level="2">Frequently Asked Questions</a-typography-title>
      <a-collapse :default-active-key="['1']" style="margin-top: 24px;">
        <a-collapse-item header="How does the recommendation system work?" key="1">
          <div>Our AI-powered system analyzes your preferences from the questionnaire and your activity interactions to suggest similar activities you'll love. The more you use FunTime, the better the recommendations become!</div>
        </a-collapse-item>
        <a-collapse-item header="Is FunTime free to use?" key="2">
          <div>Yes! FunTime is completely free for users. We help you discover activities without any cost.</div>
        </a-collapse-item>
        <a-collapse-item header="How accurate are the activity details?" key="3">
          <div>All activity information is sourced from TripAdvisor and regularly updated. You'll find current pricing, ratings, and location details for each activity.</div>
        </a-collapse-item>
        <a-collapse-item header="Can I book activities through FunTime?" key="4">
          <div>FunTime helps you discover activities. For bookings, we provide direct links to the activity providers' websites where you can make reservations.</div>
        </a-collapse-item>
        <a-collapse-item header="What makes FunTime different?" key="5">
          <div>Unlike generic activity lists, FunTime uses machine learning to understand your preferences and provides personalized recommendations tailored specifically to your interests.</div>
        </a-collapse-item>
      </a-collapse>
    </div>

    <!-- Partners -->
    <div class="section" style="margin-bottom: 64px;">
      <a-typography-title :level="2">Our Community Partners</a-typography-title>
      <a-space wrap>
        <img v-for="(logo, i) in partnerLogos" :key="i" :src="logo" alt="logo" style="height: 40px" />
      </a-space>
    </div>

    <!-- Footer -->
    <a-layout-footer style="background-color: #f9fafb; padding: 24px; text-align: center; font-size: 14px; color: #555;">
      <a-space direction="vertical">
        <div>© 2025 FunTime | Designed for Cardiff teens and families</div>
        <div>Email: contact@funtime.org | About Us | Privacy Policy</div>
      </a-space>
    </a-layout-footer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import {
  IconBulb,
  IconSearch,
  IconMessage,
  IconStar,
  IconCalendar,
  IconHeart,
  IconFire,
  IconLocation,
  IconImage,
  IconArrowRight
} from '@arco-design/web-vue/es/icon';
import UserMenu from '../components/user/UserMenu.vue';
import { useRouter } from 'vue-router';
import { getPersonalizedRecommendations, getActivities, likeActivity as likeActivityAPI } from '../api/activities';
import { useAuthStore } from '../stores/auth';

const router = useRouter();
const recommendations = ref([]);
const popularActivities = ref([]);
const loading = ref(true);
const searchQuery = ref('');

const handleMenuClick = (key) => {
  if (key === 'login') {
    router.push('/login');
  } else if (key === 'home') {
    router.push('/');
  } else if (key === 'activities') {
    router.push('/activities');
  } else if (key === 'features') {
    router.push('/features');
  } else if (key === 'about') {
    router.push('/about');
  } else if (key === 'faq') {
    router.push('/faq');
  }
};

const viewActivity = (activityId) => {
  router.push(`/activities/${activityId}`);
};

const likeActivity = async (activityId) => {
  try {
    await likeActivityAPI(activityId);
  } catch (error) {
    console.error('Failed to like activity:', error);
  }
};

const handleSearch = (value) => {
  if (value.trim()) {
    router.push(`/activities?search=${encodeURIComponent(value.trim())}`);
  } else {
    router.push('/activities');
  }
};

const searchByCategory = (category) => {
  router.push(`/activities?type=${encodeURIComponent(category)}`);
};

const formatLocation = (location) => {
  if (location.length > 50) {
    return location.substring(0, 50) + '...';
  }
  return location;
};

const loadRecommendations = async () => {
  try {
    // Only load recommendations if user is authenticated
    const authStore = useAuthStore()
    if (!authStore.access) {
      recommendations.value = [];
      return;
    }
    
    const response = await getPersonalizedRecommendations();
    recommendations.value = response.data || [];
  } catch (error) {
    console.log('No personalized recommendations available');
    recommendations.value = [];
  }
};

const loadPopularActivities = async () => {
  try {
    const response = await getActivities();
    // Sort by rating and take top activities
    popularActivities.value = response.data
      .filter(activity => activity.rating && parseFloat(activity.rating) >= 4.0)
      .sort((a, b) => parseFloat(b.rating) - parseFloat(a.rating))
      .slice(0, 9);
  } catch (error) {
    console.error('Failed to load popular activities:', error);
  }
};

onMounted(async () => {
  await Promise.all([
    loadRecommendations(),
    loadPopularActivities()
  ]);
  loading.value = false;
});



const features = [
  { title: 'Smart Recommendations', description: 'AI-based personalized activity suggestions.', icon: IconBulb },
  { title: 'Easy Filtering', description: 'Search by time, category, location, and price.', icon: IconSearch },
  { title: 'Community Reviews', description: 'See what others think before you join.', icon: IconMessage },
  { title: 'Top-Rated Activities', description: 'Handpicked programs loved by users.', icon: IconStar },
  { title: 'Weekly Planner', description: 'Schedule your week with fun in mind.', icon: IconCalendar },
  { title: 'Track Favorites', description: 'Bookmark and review activities you love.', icon: IconHeart }
];

const categories = [
  'Escape Games', 
  'Game & Entertainment Centers', 
  'Sports Complexes', 
  'Movie Theaters', 
  'Miniature Golf',
  'Climbing & Bouldering',
  'Go-Karting',
  'Paintball & Laser Tag'
];

const featuredActivities = [
  { id: 1, name: 'Python Coding Club', image: '/img/python.jpg', description: 'Learn programming basics every Saturday.' },
  { id: 2, name: 'Youth Music Jam', image: '/img/music.jpg', description: 'Join local teens and create music together.' },
  { id: 3, name: 'Volunteer with Animals', image: '/img/animals.jpg', description: 'Help at a local rescue shelter.' }
];

const testimonials = [
  { author: "Sarah (Parent)", content: 'FunTime helped us discover amazing escape rooms our whole family loves. The recommendations were spot-on!' },
  { author: 'James, 23', content: 'Found the perfect climbing gym through FunTime. The personalized suggestions really work!' },
  { author: 'Emma & Tom', content: 'We tried 5 new activities this month thanks to FunTime. From go-karting to mini golf - all winners!' },
];

const faqs = [
  { q: 'Is FunTime free to use?', a: 'Yes! FunTime is 100% free for users and clubs.' },
  { q: "Can I suggest an activity?', a: 'Absolutely. There's a form on the Contact Us page."},
  { q: 'Are reviews moderated?', a: 'Yes, we ensure all reviews are respectful and constructive.' }
];

const partnerLogos = [
  '/logos/council.png',
  '/logos/youth.png',
  '/logos/stemclub.png'
];

</script>

<style scoped>
.recommendation-card {
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s ease;
}

.recommendation-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
}

.recommendation-image {
  position: relative;
}

.recommendation-badge {
  position: absolute;
  top: 12px;
  right: 12px;
  background: linear-gradient(135deg, #ff6b6b, #ff8e53);
  color: white;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  display: flex;
  align-items: center;
}

.recommendation-content {
  padding: 16px;
}

.recommendation-title {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 8px 0;
  line-height: 1.3;
  color: #1d2129;
}

.recommendation-type {
  font-size: 14px;
  color: #86909c;
  margin: 0 0 12px 0;
}

.recommendation-rating {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.rating-text {
  font-size: 13px;
  color: #86909c;
}

.recommendation-location {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 16px;
  font-size: 13px;
  color: #86909c;
}

.recommendation-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

@media (max-width: 768px) {
  .recommendation-content {
    padding: 12px;
  }
  
  .recommendation-title {
    font-size: 14px;
  }
}
</style>