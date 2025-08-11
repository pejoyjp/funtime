<template>
  <div style="padding: 32px; max-width: 1200px; margin: 0 auto;">
    <div style="display: flex;">
      <a-menu mode="horizontal" theme="light" selected-keys="['features']" @menu-item-click="handleMenuClick">
        <a-menu-item key="home">Home</a-menu-item>
        <a-menu-item key="activities">Activities</a-menu-item>
        <a-menu-item key="features">Features</a-menu-item>
        <a-menu-item key="about">About</a-menu-item>
        <a-menu-item key="faq">FAQ</a-menu-item>
        <a-menu-item key="login">Login</a-menu-item>
      </a-menu>
      <UserMenu/>
    </div>

    <!-- Hero Section -->
    <a-card class="hero" 
            bordered={false} 
            style=" background: linear-gradient(to right, #4f46e5, #3b82f6); 
                    color: white; 
                    padding: 40px; 
                    text-align: center; 
                    margin-bottom: 48px;"
    >
      <div class="hero-content">
        <h1 class="hero-title" style="font-size: 36px; font-weight: bold; color: white;">FunTime Features</h1>
        <p class="hero-subtitle" style="font-size: 18px; margin: 12px 0; color: white;">
          Discover all the powerful features that make FunTime the best platform for finding activities in Cardiff.
        </p>
      </div>
    </a-card>

    <!-- Core Features -->
    <div class="section" style="margin-bottom: 64px;">
      <a-typography-title :level="2" class="section-title" style="margin-bottom: 24px; text-align: center;">What FunTime Offers</a-typography-title>
      <a-grid :cols="3" :colGap="24" :rowGap="24">
        <a-grid-item v-for="(feature, index) in features" :key="index">
          <a-card :title="feature.title" :bordered="false" class="feature-card">
            <component :is="feature.icon" size="48" style="margin-bottom: 16px; color: #4f46e5;" />
            <p style="font-size: 16px; line-height: 1.6;">{{ feature.description }}</p>
            <div v-if="feature.details" style="margin-top: 16px;">
              <a-typography-text type="secondary" style="font-size: 14px;">{{ feature.details }}</a-typography-text>
            </div>
          </a-card>
        </a-grid-item>
      </a-grid>
    </div>

    <!-- Advanced Features -->
    <div class="section" style="margin-bottom: 64px;">
      <a-typography-title :level="2" style="margin-bottom: 24px; text-align: center;">Advanced Capabilities</a-typography-title>
      <a-grid :cols="2" :colGap="32" :rowGap="32">
        <a-grid-item v-for="(feature, index) in advancedFeatures" :key="index">
          <a-card :bordered="false" class="advanced-feature-card">
            <div style="display: flex; align-items: flex-start; gap: 16px;">
              <component :is="feature.icon" size="40" style="color: #4f46e5; margin-top: 4px;" />
              <div>
                <h3 style="margin: 0 0 8px 0; font-size: 18px; font-weight: 600;">{{ feature.title }}</h3>
                <p style="margin: 0 0 12px 0; color: #86909c; line-height: 1.6;">{{ feature.description }}</p>
                <ul style="margin: 0; padding-left: 20px; color: #86909c;">
                  <li v-for="benefit in feature.benefits" :key="benefit" style="margin-bottom: 4px;">{{ benefit }}</li>
                </ul>
              </div>
            </div>
          </a-card>
        </a-grid-item>
      </a-grid>
    </div>

    <!-- How It Works -->
    <div class="section" style="margin-bottom: 64px;">
      <a-typography-title :level="2" style="margin-bottom: 24px; text-align: center;">How FunTime Works</a-typography-title>
      <a-steps :current="3" style="margin-bottom: 32px;">
        <a-step v-for="(step, index) in howItWorks" :key="index" :title="step.title" :description="step.description" />
      </a-steps>
    </div>

    <!-- Call to Action -->
    <div class="section explore-cta" style="text-align: center; margin-top: 48px; margin-bottom: 64px;">
      <a-typography-title :level="3">Ready to Experience These Features?</a-typography-title>
      <p style="color: #86909c; margin-bottom: 24px;">Join thousands of users who have discovered amazing activities through FunTime!</p>
      <a-space>
        <a-button type="primary" size="large" @click="$router.push('/questionnaire')">Get Started</a-button>
        <a-button size="large" @click="$router.push('/activities')">Browse Activities</a-button>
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
import { ref } from 'vue';
import {
  IconBulb,
  IconSearch,
  IconMessage,
  IconStar,
  IconCalendar,
  IconHeart,
  IconRobot,
  IconLocation,
  IconSafe,
  IconSync
} from '@arco-design/web-vue/es/icon';
import UserMenu from '../components/user/UserMenu.vue';
import { useRouter } from 'vue-router';

const router = useRouter();

const handleMenuClick = (key) => {
  if (key === 'home') {
    router.push('/');
  } else if (key === 'activities') {
    router.push('/activities');
  } else if (key === 'features') {
    router.push('/features');
  } else if (key === 'about') {
    router.push('/about');
  } else if (key === 'faq') {
    router.push('/faq');
  } else if (key === 'login') {
    router.push('/login');
  }
};

const features = [
  { 
    title: 'Smart Recommendations', 
    description: 'AI-powered personalized activity suggestions based on your preferences and behavior.', 
    icon: IconBulb,
    details: 'Our machine learning algorithm analyzes your interests to suggest perfect activities.'
  },
  { 
    title: 'Easy Filtering', 
    description: 'Advanced search and filtering options by time, category, location, and price.', 
    icon: IconSearch,
    details: 'Find exactly what you\'re looking for with our intuitive search system.'
  },
  { 
    title: 'Community Reviews', 
    description: 'Read authentic reviews from real users to make informed decisions.', 
    icon: IconMessage,
    details: 'All reviews are moderated to ensure quality and authenticity.'
  },
  { 
    title: 'Top-Rated Activities', 
    description: 'Discover the highest-rated activities loved by the Cardiff community.', 
    icon: IconStar,
    details: 'Activities are ranked based on user ratings and engagement.'
  },
  { 
    title: 'Weekly Planner', 
    description: 'Plan your week with our integrated calendar and scheduling features.', 
    icon: IconCalendar,
    details: 'Never miss an activity with our smart reminder system.'
  },
  { 
    title: 'Track Favorites', 
    description: 'Bookmark activities you love and build your personal activity collection.', 
    icon: IconHeart,
    details: 'Create wishlists and share your favorite activities with friends.'
  }
];

const advancedFeatures = [
  {
    title: 'AI-Powered Matching',
    description: 'Our advanced algorithm learns from your preferences to provide increasingly accurate recommendations.',
    icon: IconRobot,
    benefits: [
      'Personalized suggestions based on your activity history',
      'Continuous learning from your interactions',
      'Smart categorization of your interests'
    ]
  },
  {
    title: 'Location Intelligence',
    description: 'Find activities near you with our smart location-based discovery system.',
    icon: IconLocation,
    benefits: [
      'GPS-based activity discovery',
      'Distance and travel time calculations',
      'Neighborhood-specific recommendations'
    ]
  },
  {
    title: 'Safety & Trust',
    description: 'All activities are verified and reviewed to ensure a safe and enjoyable experience.',
    icon: IconSafe,
    benefits: [
      'Verified activity providers',
      'Safety ratings and guidelines',
      'Community-driven quality assurance'
    ]
  },
  {
    title: 'Real-Time Updates',
    description: 'Stay informed with live updates on activity availability, pricing, and schedules.',
    icon: IconSync,
    benefits: [
      'Live availability checking',
      'Price change notifications',
      'Schedule update alerts'
    ]
  }
];

const howItWorks = [
  {
    title: 'Sign Up',
    description: 'Create your free account and tell us about your interests'
  },
  {
    title: 'Take Survey',
    description: 'Complete our quick questionnaire to personalize your experience'
  },
  {
    title: 'Get Recommendations',
    description: 'Receive AI-powered suggestions tailored to your preferences'
  },
  {
    title: 'Discover & Enjoy',
    description: 'Explore activities and start having fun in Cardiff!'
  }
];
</script>

<style scoped>
.feature-card {
  text-align: center;
  padding: 24px;
  border-radius: 12px;
  transition: all 0.3s ease;
  height: 100%;
}

.feature-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
}

.advanced-feature-card {
  padding: 24px;
  border-radius: 12px;
  transition: all 0.3s ease;
  height: 100%;
}

.advanced-feature-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

@media (max-width: 768px) {
  .feature-card, .advanced-feature-card {
    padding: 16px;
  }
}
</style>