<template>
  <div style="padding: 32px; max-width: 1200px; margin: 0 auto;">
    <div style="display: flex;">
      <a-menu mode="horizontal" theme="light" selected-keys="['faq']" @menu-item-click="handleMenuClick">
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
        <h1 class="hero-title" style="font-size: 36px; font-weight: bold;">Frequently Asked Questions</h1>
        <p class="hero-subtitle" style="font-size: 18px; margin: 12px 0;">
          Find answers to common questions about FunTime and how to make the most of our platform.
        </p>
      </div>
    </a-card>

    <!-- Search FAQ -->
    <div class="section" style="margin-bottom: 48px;">
      <a-input-search
        v-model="searchQuery"
        placeholder="Search for answers..."
        size="large"
        style="max-width: 600px; margin: 0 auto; display: block;"
        @search="handleSearch"
      />
    </div>

    <!-- FAQ Categories -->
    <div class="section" style="margin-bottom: 32px;">
      <a-space wrap style="justify-content: center;">
        <a-tag 
          v-for="category in categories" 
          :key="category"
          :color="selectedCategory === category ? 'arcoblue' : 'default'"
          size="large"
          style="cursor: pointer; margin-bottom: 8px;"
          @click="filterByCategory(category)"
        >
          {{ category }}
        </a-tag>
      </a-space>
    </div>

    <!-- FAQ Content -->
    <div class="section" style="margin-bottom: 64px;">
      <a-collapse :default-active-key="['1']" style="margin-top: 24px;">
        <a-collapse-item 
          v-for="(faq, index) in filteredFaqs" 
          :key="index + 1"
          :header="faq.question" 
        >
          <div style="line-height: 1.6; color: #86909c;">
            <p v-html="faq.answer"></p>
            <div v-if="faq.relatedLinks" style="margin-top: 16px;">
              <a-typography-text type="secondary" style="font-weight: 500;">Related:</a-typography-text>
              <a-space wrap style="margin-top: 8px;">
                <a-button 
                  v-for="link in faq.relatedLinks" 
                  :key="link.text"
                  type="text" 
                  size="small"
                  @click="handleRelatedLink(link.action)"
                >
                  {{ link.text }}
                </a-button>
              </a-space>
            </div>
          </div>
        </a-collapse-item>
      </a-collapse>
    </div>

    <!-- Contact Support -->
    <div class="section" style="margin-bottom: 64px;">
      <a-card :bordered="false" style="text-align: center; background: #f9fafb; padding: 32px;">
        <IconCustomerService size="48" style="color: #4f46e5; margin-bottom: 16px;" />
        <a-typography-title :level="3" style="margin-bottom: 16px;">Still Have Questions?</a-typography-title>
        <p style="color: #86909c; margin-bottom: 24px; max-width: 600px; margin-left: auto; margin-right: auto;">
          Can't find what you're looking for? Our friendly support team is here to help you get the most out of FunTime.
        </p>
        <a-space>
          <a-button type="primary" size="large">
            <template #icon><IconEmail /></template>
            Contact Support
          </a-button>
          <a-button size="large">
            <template #icon><IconMessage /></template>
            Live Chat
          </a-button>
        </a-space>
      </a-card>
    </div>

    <!-- Popular Articles -->
    <div class="section" style="margin-bottom: 64px;">
      <a-typography-title :level="2" style="margin-bottom: 24px; text-align: center;">Popular Help Articles</a-typography-title>
      <a-grid :cols="3" :colGap="24" :rowGap="24">
        <a-grid-item v-for="(article, index) in popularArticles" :key="index">
          <a-card :bordered="false" class="article-card" @click="handleArticleClick(article.link)">
            <component :is="article.icon" size="32" style="color: #4f46e5; margin-bottom: 12px;" />
            <h3 style="margin: 0 0 8px 0; font-size: 16px; font-weight: 600;">{{ article.title }}</h3>
            <p style="margin: 0; color: #86909c; font-size: 14px;">{{ article.description }}</p>
          </a-card>
        </a-grid-item>
      </a-grid>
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
import { ref, computed } from 'vue';
import {
  IconCustomerService,
  IconEmail,
  IconMessage,
  IconBulb,
  IconSafe,
  IconUser
} from '@arco-design/web-vue/es/icon';
import UserMenu from '../components/user/UserMenu.vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const searchQuery = ref('');
const selectedCategory = ref('All');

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

const handleSearch = (value) => {
  searchQuery.value = value;
};

const filterByCategory = (category) => {
  selectedCategory.value = category;
};

const handleRelatedLink = (action) => {
  if (action.startsWith('/')) {
    router.push(action);
  } else {
    // Handle other actions like scrolling to sections
    console.log('Action:', action);
  }
};

const handleArticleClick = (link) => {
  if (link.startsWith('/')) {
    router.push(link);
  }
};

const categories = ['All', 'Getting Started', 'Account', 'Recommendations', 'Activities', 'Technical', 'Privacy & Safety'];

const faqs = [
  {
    category: 'Getting Started',
    question: 'How does the recommendation system work?',
    answer: 'Our AI-powered system analyzes your preferences from the questionnaire and your activity interactions to suggest similar activities you\'ll love. The more you use FunTime, the better the recommendations become! We use machine learning algorithms that consider factors like your interests, location preferences, activity history, and ratings.',
    relatedLinks: [
      { text: 'Take Questionnaire', action: '/questionnaire' },
      { text: 'View Features', action: '/features' }
    ]
  },
  {
    category: 'Getting Started',
    question: 'Is FunTime free to use?',
    answer: 'Yes! FunTime is completely free for users. We help you discover activities without any cost. Our revenue comes from partnerships with activity providers, but this never affects our recommendations - we always prioritize what\'s best for you.',
    relatedLinks: [
      { text: 'Sign Up Now', action: '/register' }
    ]
  },
  {
    category: 'Activities',
    question: 'How accurate are the activity details?',
    answer: 'All activity information is sourced from TripAdvisor and regularly updated. You\'ll find current pricing, ratings, and location details for each activity. We also verify information through our community of users who provide real-time updates.',
    relatedLinks: [
      { text: 'Browse Activities', action: '/activities' }
    ]
  },
  {
    category: 'Activities',
    question: 'Can I book activities through FunTime?',
    answer: 'FunTime helps you discover activities. For bookings, we provide direct links to the activity providers\' websites where you can make reservations. This ensures you get the best prices and most up-to-date availability.',
    relatedLinks: [
      { text: 'Find Activities', action: '/activities' }
    ]
  },
  {
    category: 'Recommendations',
    question: 'What makes FunTime different from other activity platforms?',
    answer: 'Unlike generic activity lists, FunTime uses machine learning to understand your preferences and provides personalized recommendations tailored specifically to your interests. We focus on Cardiff specifically, giving you local insights and community-driven recommendations.',
    relatedLinks: [
      { text: 'Learn More', action: '/about' },
      { text: 'See Features', action: '/features' }
    ]
  },
  {
    category: 'Account',
    question: 'How do I update my preferences?',
    answer: 'You can update your preferences anytime by retaking the questionnaire or updating your profile settings. Your recommendations will automatically adjust based on your new preferences within 24 hours.',
    relatedLinks: [
      { text: 'Update Profile', action: '/profile' },
      { text: 'Retake Survey', action: '/questionnaire' }
    ]
  },
  {
    category: 'Account',
    question: 'Can I delete my account?',
    answer: 'Yes, you can delete your account at any time from your profile settings. This will permanently remove all your data, preferences, and activity history. Please note that this action cannot be undone.',
    relatedLinks: [
      { text: 'Manage Account', action: '/profile' }
    ]
  },
  {
    category: 'Technical',
    question: 'Why aren\'t I getting recommendations?',
    answer: 'If you\'re not seeing recommendations, make sure you\'ve completed the initial questionnaire. Also, try interacting with activities (liking, viewing details) to help our system learn your preferences. New users may need 24-48 hours for the first recommendations to appear.',
    relatedLinks: [
      { text: 'Complete Questionnaire', action: '/questionnaire' },
      { text: 'Browse Activities', action: '/activities' }
    ]
  },
  {
    category: 'Technical',
    question: 'The website is running slowly. What should I do?',
    answer: 'Try refreshing the page or clearing your browser cache. If the problem persists, check your internet connection or try using a different browser. You can also contact our support team for technical assistance.',
    relatedLinks: [
      { text: 'Contact Support', action: 'contact' }
    ]
  },
  {
    category: 'Privacy & Safety',
    question: 'How do you protect my personal data?',
    answer: 'We take privacy seriously and follow GDPR guidelines. Your personal data is encrypted and never shared with third parties without your consent. We only use your information to improve recommendations and provide better service.',
    relatedLinks: [
      { text: 'Privacy Policy', action: '/privacy' }
    ]
  },
  {
    category: 'Privacy & Safety',
    question: 'Are the activities safe for children?',
    answer: 'All activities listed on FunTime are from verified providers. However, we recommend checking age restrictions and safety guidelines for each activity. Parents should always supervise children and verify safety measures with activity providers.',
    relatedLinks: [
      { text: 'Safety Guidelines', action: '/safety' }
    ]
  },
  {
    category: 'Activities',
    question: 'How do I suggest a new activity?',
    answer: 'We love community suggestions! You can suggest new activities through our contact form or by emailing us directly. Include details like location, activity type, and why you think it would be great for the Cardiff community.',
    relatedLinks: [
      { text: 'Contact Us', action: 'contact' }
    ]
  },
  {
    category: 'Recommendations',
    question: 'Can I share my favorite activities with friends?',
    answer: 'Yes! You can share individual activities through social media or direct links. We\'re also working on a feature that will let you create and share custom activity lists with friends and family.',
    relatedLinks: [
      { text: 'My Favorites', action: '/profile' }
    ]
  }
];

const popularArticles = [
  {
    title: 'Getting Started Guide',
    description: 'Learn how to set up your account and get your first recommendations',
    icon: IconBulb,
    link: '/guide/getting-started'
  },
  {
    title: 'Safety Guidelines',
    description: 'Important safety information for activities and events',
    icon: IconSafe,
    link: '/guide/safety'
  },
  {
    title: 'Account Management',
    description: 'How to manage your profile, preferences, and privacy settings',
    icon: IconUser,
    link: '/guide/account'
  }
];

const filteredFaqs = computed(() => {
  let filtered = faqs;
  
  // Filter by category
  if (selectedCategory.value !== 'All') {
    filtered = filtered.filter(faq => faq.category === selectedCategory.value);
  }
  
  // Filter by search query
  if (searchQuery.value.trim()) {
    const query = searchQuery.value.toLowerCase();
    filtered = filtered.filter(faq => 
      faq.question.toLowerCase().includes(query) || 
      faq.answer.toLowerCase().includes(query)
    );
  }
  
  return filtered;
});
</script>

<style scoped>
.article-card {
  text-align: center;
  padding: 24px;
  border-radius: 12px;
  transition: all 0.3s ease;
  cursor: pointer;
  height: 100%;
}

.article-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
}

@media (max-width: 768px) {
  .article-card {
    padding: 16px;
  }
}
</style>