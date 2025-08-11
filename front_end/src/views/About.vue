<template>
  <div style="padding: 32px; max-width: 1200px; margin: 0 auto;">
    <div style="display: flex;">
      <a-menu mode="horizontal" theme="light" selected-keys="['about']" @menu-item-click="handleMenuClick">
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
        <h1 class="hero-title" style="font-size: 36px; font-weight: bold;">About FunTime</h1>
        <p class="hero-subtitle" style="font-size: 18px; margin: 12px 0;">
          Cardiff University Computer Science Master's Dissertation Project 2024
        </p>
      </div>
    </a-card>

    <!-- Our Mission -->
    <div class="section" style="margin-bottom: 64px;">
      <a-typography-title :level="2" style="margin-bottom: 24px; text-align: center;">Project Goal</a-typography-title>
      <a-card :bordered="false" style="text-align: center; padding: 32px;">
        <IconBulb size="64" style="color: #4f46e5; margin-bottom: 24px;" />
        <a-typography-title :level="3" style="margin-bottom: 16px;">Activity Discovery for Cardiff</a-typography-title>
        <p style="font-size: 18px; line-height: 1.8; color: #86909c; max-width: 800px; margin: 0 auto;">
          A simple web application that helps users find activities in Cardiff based on their interests. The project explores basic recommendation system concepts using content-based filtering to suggest relevant activities.
        </p>
      </a-card>
    </div>

    <!-- Project Overview -->
    <div class="section" style="margin-bottom: 64px;">
      <a-typography-title :level="2" style="margin-bottom: 24px; text-align: center;">Project Overview</a-typography-title>
      <a-grid :cols="2" :colGap="32" :rowGap="32">
        <a-grid-item>
          <a-card :bordered="false" class="story-card">
            <IconHeart size="40" style="color: #ff6b6b; margin-bottom: 16px;" />
            <h3 style="margin: 0 0 16px 0; font-size: 20px; font-weight: 600;">Research Focus</h3>
            <p style="line-height: 1.6; color: #86909c;">
              This dissertation project studies basic recommendation system concepts and their application in activity discovery. It implements simple content-based filtering to match users with activities they might enjoy.
            </p>
          </a-card>
        </a-grid-item>
        <a-grid-item>
          <a-card :bordered="false" class="story-card">
            <IconRobot size="40" style="color: #4f46e5; margin-bottom: 16px;" />
            <h3 style="margin: 0 0 16px 0; font-size: 20px; font-weight: 600;">Implementation</h3>
            <p style="line-height: 1.6; color: #86909c;">
              Built using Vue.js 3 for the frontend and Django for the backend. The project implements basic text analysis and similarity matching to provide activity suggestions based on user preferences.
            </p>
          </a-card>
        </a-grid-item>
      </a-grid>
    </div>

    <!-- Features -->
    <div class="section" style="margin-bottom: 64px;">
      <a-typography-title :level="2" style="margin-bottom: 24px; text-align: center;">Key Features</a-typography-title>
      <a-grid :cols="3" :colGap="24" :rowGap="24">
        <a-grid-item v-for="(value, index) in values" :key="index">
          <a-card :bordered="false" class="value-card">
            <component :is="value.icon" size="48" :style="{ color: value.color, marginBottom: '16px' }" />
            <h3 style="margin: 0 0 12px 0; font-size: 18px; font-weight: 600;">{{ value.title }}</h3>
            <p style="line-height: 1.6; color: #86909c;">{{ value.description }}</p>
          </a-card>
        </a-grid-item>
      </a-grid>
    </div>

    

    <!-- Try It -->
    <div class="section explore-cta" style="text-align: center; margin-top: 48px; margin-bottom: 64px;">
      <a-typography-title :level="3">Try the Demo</a-typography-title>
      <p style="color: #86909c; margin-bottom: 24px;">Test our activity recommendation system</p>
      <a-space>
        <a-button type="primary" size="large" @click="$router.push('/questionnaire')">Start Demo</a-button>
        <a-button size="large" @click="$router.push('/activities')">Browse Activities</a-button>
      </a-space>
    </div>

    <!-- Footer -->
    <a-layout-footer style="background-color: #f9fafb; padding: 24px; text-align: center; font-size: 14px; color: #555;">
      <a-space direction="vertical">
        <div>© 2024 FunTime | Cardiff University MSc Project</div>
        <div>Contact: student.name@cardiff.ac.uk</div>
      </a-space>
    </a-layout-footer>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import {
  IconBulb,
  IconHeart,
  IconRobot,
  IconSafe,
  IconUser,
  IconStar,
  IconFire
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

const values = [
  {
    title: 'Easy to Use',
    description: 'Simple interface for finding activities in Cardiff based on your interests.',
    icon: IconHeart,
    color: '#ff6b6b'
  },
  {
    title: 'Smart Matching',
    description: 'Basic recommendation system to suggest activities you might enjoy.',
    icon: IconRobot,
    color: '#4f46e5'
  },
  {
    title: 'Local Focus',
    description: 'Curated selection of activities available in the Cardiff area.',
    icon: IconSafe,
    color: '#52c41a'
  }
];

const stats = [
  { number: '50+', label: 'Test Users' },
  { number: '100+', label: 'Activities' },
  { number: '500+', label: 'Recommendations' },
  { number: '4.0★', label: 'Test Rating' }
];

const testimonials = [
  { 
    author: "Test User 1", 
    content: 'The app helped me find some interesting activities in Cardiff. The recommendations were generally relevant to my interests.' 
  },
  { 
    author: 'Test User 2', 
    content: 'Easy to use interface and decent suggestions. Could use more activity options but works well for a student project.' 
  },
  { 
    author: 'Test User 3', 
    content: 'Interesting concept for finding local activities. The basic recommendation system shows promise.' 
  }
];
</script>

<style scoped>
.story-card, .value-card, .team-card, .stat-card {
  text-align: center;
  padding: 24px;
  border-radius: 12px;
  transition: all 0.3s ease;
  height: 100%;
}

.story-card:hover, .value-card:hover, .team-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
}

.stat-card {
  background: linear-gradient(135deg, #f0f9ff, #e0f2fe);
}

.team-avatar {
  display: flex;
  justify-content: center;
  margin-bottom: 16px;
}

@media (max-width: 768px) {
  .story-card, .value-card, .team-card, .stat-card {
    padding: 16px;
  }
}
</style>