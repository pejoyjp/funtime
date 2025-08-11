<template>
  <div class="container mx-auto p-6 max-w-4xl">
    <a-card class="mb-6">
      <h1 class="text-3xl font-bold mb-4">Welcome! Let's Personalize Your Experience</h1>
      <p class="text-gray-600 mb-4">
        Help us recommend the perfect activities for you by answering a few quick questions. 
        This will only take a few minutes and will greatly improve your recommendations.
      </p>
      <a-progress 
        :percent="progressPercent" 
        size="large"
        :show-info="true"
        class="mb-4"
      />
      <p class="text-sm text-gray-500">
        Question {{ currentQuestionIndex + 1 }} of {{ questions.length || 0 }}
      </p>
    </a-card>

    <div v-if="loading" class="text-center py-8">
      <a-spin size="large" />
      <p class="mt-4 text-gray-600">Loading questionnaire...</p>
    </div>

    <div v-else-if="error" class="text-center py-8">
      <a-card>
        <div class="text-red-500 mb-4">
          <h2 class="text-xl font-bold mb-2">Error</h2>
          <p>{{ error }}</p>
        </div>
        <a-button type="primary" @click="router.go(0)">
          Retry
        </a-button>
      </a-card>
    </div>

    <div v-else-if="questions.length > 0 && !completed && !error">
      <a-card class="mb-6">
        <div class="min-h-96">
          <h2 class="text-xl font-semibold mb-6">
            {{ currentQuestion.question_text }}
          </h2>

          <!-- Multiple Choice -->
          <div v-if="currentQuestion.question_type === 'multiple_choice'" class="space-y-3">
            <a-radio-group 
              v-model="answers[currentQuestion.id]" 
              direction="vertical"
              class="w-full"
            >
              <a-radio 
                v-for="option in currentQuestion.options" 
                :key="option" 
                :value="option"
                class="mb-3 p-3 border rounded-lg hover:bg-blue-50 w-full"
              >
                {{ option }}
              </a-radio>
            </a-radio-group>
          </div>

          <!-- Checkbox -->
          <div v-if="currentQuestion.question_type === 'checkbox'" class="space-y-3">
            <a-checkbox-group 
              v-model="answers[currentQuestion.id]" 
              direction="vertical"
              class="w-full"
            >
              <a-checkbox 
                v-for="option in currentQuestion.options" 
                :key="option" 
                :value="option"
                class="mb-3 p-3 border rounded-lg hover:bg-blue-50 w-full"
              >
                {{ option }}
              </a-checkbox>
            </a-checkbox-group>
          </div>

          <!-- Rating -->
          <div v-if="currentQuestion.question_type === 'rating'" class="text-center">
            <a-rate 
              v-model="answers[currentQuestion.id]" 
              :count="5" 
              size="large"
              allow-half
            />
            <p class="mt-2 text-gray-600">Rate from 1 to 5 stars</p>
          </div>

          <!-- Text Input -->
          <div v-if="currentQuestion.question_type === 'text'">
            <a-textarea 
              v-model="answers[currentQuestion.id]"
              :rows="4"
              :max-length="500"
              show-word-limit
              placeholder="Tell us about your interests..."
            />
          </div>
        </div>

        <a-divider />

        <!-- Error message for submission failures -->
        <div v-if="error && !loading" class="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg">
          <p class="text-red-600 text-sm">{{ error }}</p>
        </div>

        <div class="flex justify-between">
          <a-button 
            @click="previousQuestion" 
            :disabled="currentQuestionIndex === 0"
            size="large"
          >
            <template #icon>
              <icon-left />
            </template>
            Previous
          </a-button>

          <div class="space-x-3">
            <a-button 
              @click="skipQuestion" 
              size="large"
              v-if="currentQuestionIndex < questions.length - 1"
            >
              Skip
            </a-button>
            
            <a-button 
              @click="nextQuestion" 
              type="primary" 
              size="large"
              :disabled="!isCurrentQuestionAnswered"
              :loading="submitting"
            >
              {{ currentQuestionIndex < questions.length - 1 ? 'Next' : 'Complete' }}
              <template #icon>
                <icon-right v-if="currentQuestionIndex < questions.length - 1" />
                <icon-check v-else />
              </template>
            </a-button>
          </div>
        </div>
      </a-card>
    </div>

    <!-- No questions available -->
    <div v-else-if="!loading && !error && questions.length === 0" class="text-center py-8">
      <a-card>
        <div class="text-gray-500 mb-4">
          <h2 class="text-xl font-bold mb-2">No Questions Available</h2>
          <p>There are no questionnaire questions available at the moment.</p>
        </div>
        <a-button type="primary" @click="router.push('/activities')">
          Browse Activities
        </a-button>
      </a-card>
    </div>

    <!-- Completion Screen -->
    <div v-else-if="completed" class="text-center py-12">
      <a-card>
        <div class="mb-6">
          <icon-check-circle class="text-6xl text-green-500 mx-auto mb-4" />
          <h2 class="text-2xl font-bold mb-4">Thank You!</h2>
          <p class="text-gray-600 mb-6">
            Your preferences have been saved. We'll now be able to provide you with 
            personalized activity recommendations that match your interests.
          </p>
        </div>
        
        <div class="space-x-4">
          <a-button 
            type="primary" 
            size="large"
            @click="viewRecommendations"
          >
            See My Recommendations
          </a-button>
          
          <a-button 
            size="large"
            @click="browseActivities"
          >
            Browse All Activities
          </a-button>
        </div>
      </a-card>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { 
  IconLeft, 
  IconRight, 
  IconCheck, 
  IconCheckCircle 
} from '@arco-design/web-vue/es/icon'
import { 
  getQuestionnaireQuestions, 
  submitQuestionnaireAnswers 
} from '../api/questionnaire'

const router = useRouter()

const loading = ref(true)
const questions = ref([])
const answers = ref({})
const currentQuestionIndex = ref(0)
const completed = ref(false)
const submitting = ref(false)
const error = ref(null)

const currentQuestion = computed(() => {
  return questions.value[currentQuestionIndex.value] || {}
})

const progressPercent = computed(() => {
  if (!questions.value || questions.value.length === 0) {
    return 0
  }
  return Math.round(((currentQuestionIndex.value + 1) / questions.value.length) * 100)
})

const isCurrentQuestionAnswered = computed(() => {
  if (!currentQuestion.value.id) return false
  
  const answer = answers.value[currentQuestion.value.id]
  if (!answer) return false
  
  if (currentQuestion.value.question_type === 'checkbox') {
    return Array.isArray(answer) && answer.length > 0
  }
  
  if (currentQuestion.value.question_type === 'text') {
    return answer.trim().length > 0
  }
  
  return answer !== null && answer !== undefined
})

const nextQuestion = async () => {
  if (currentQuestionIndex.value < questions.value.length - 1) {
    currentQuestionIndex.value++
  } else {
    clearError() // Clear any previous errors before submitting
    await submitQuestionnaire()
  }
}

const previousQuestion = () => {
  if (currentQuestionIndex.value > 0) {
    currentQuestionIndex.value--
  }
}

const skipQuestion = () => {
  // Remove answer for this question if it exists
  if (currentQuestion.value.id) {
    delete answers.value[currentQuestion.value.id]
  }
  nextQuestion()
}

const submitQuestionnaire = async () => {
  submitting.value = true
  
  try {
    // Format answers for submission
    const formattedAnswers = Object.entries(answers.value)
      .filter(([questionId, answer]) => questionId && answer !== null && answer !== undefined)
      .map(([questionId, answer]) => ({
        question_id: parseInt(questionId),
        answer: answer
      }))
    
    await submitQuestionnaireAnswers({ answers: formattedAnswers })
    completed.value = true
  } catch (err) {
    console.error('Failed to submit questionnaire:', err)
    error.value = 'Failed to submit questionnaire. Please try again.'
  } finally {
    submitting.value = false
  }
}

const viewRecommendations = () => {
  router.push('/recommendations')
}

const browseActivities = () => {
  router.push('/activities')
}

const clearError = () => {
  error.value = null
}

onMounted(async () => {
  try {
    console.log('Loading questionnaire questions...')
    const response = await getQuestionnaireQuestions()
    console.log('API Response:', response.data)
    questions.value = response.data
    console.log('Questions loaded:', questions.value.length)
    
    // Initialize answers object
    questions.value.forEach(question => {
      if (question.question_type === 'checkbox') {
        answers.value[question.id] = []
      } else {
        answers.value[question.id] = null
      }
    })
  } catch (err) {
    console.error('Failed to load questionnaire:', err)
    console.error('Error details:', err.response?.data || err.message)
    error.value = 'Failed to load questionnaire. Please try refreshing the page.'
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding-top: 2rem;
  padding-bottom: 2rem;
}

.a-card {
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  border-radius: 12px;
}

.a-radio, .a-checkbox {
  width: 100%;
  margin: 0 !important;
}

.a-radio:hover, .a-checkbox:hover {
  background-color: #f0f9ff;
  border-color: #3b82f6;
}
</style>