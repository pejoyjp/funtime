<template>
  <div class="comments-section">
    <div class="comments-header">
      <h3>Comments ({{ comments.length }})</h3>
      <a-button @click="toggleSection" type="text" size="small">
        <template #icon>
          <icon-up v-if="isExpanded" />
          <icon-down v-else />
        </template>
        {{ isExpanded ? 'Hide' : 'Show' }}
      </a-button>
    </div>

    <div v-if="isExpanded" class="comments-content">
      <!-- Add Comment Form -->
      <div class="add-comment-form">
        <a-textarea
          v-model="newComment"
          placeholder="Write a comment..."
          :max-length="500"
          show-word-limit
          :auto-size="{ minRows: 3, maxRows: 6 }"
        />
        <div class="comment-actions">
          <a-button 
            type="primary" 
            @click="submitComment"
            :loading="submittingComment"
            :disabled="!newComment.trim()"
          >
            Post Comment
          </a-button>
        </div>
      </div>

      <!-- Comments List -->
      <div class="comments-list">
        <div v-if="loading" class="loading-state">
          <a-spin />
          <p>Loading comments...</p>
        </div>

        <div v-else-if="comments.length === 0" class="empty-state">
          <icon-message />
          <p>No comments yet. Be the first to comment!</p>
        </div>

        <div v-else class="comment-items">
          <CommentItem
            v-for="comment in comments"
            :key="comment.id"
            :comment="comment"
            :current-user="currentUser"
            @reply="handleReply"
            @edit="handleEdit"
            @delete="handleDelete"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { 
  IconUp, 
  IconDown, 
  IconMessage 
} from '@arco-design/web-vue/es/icon'
import { Message } from '@arco-design/web-vue'
import { getComments, addComment, updateComment, deleteComment, replyToComment } from '../../api/activities'
import CommentItem from './CommentItem.vue'

const props = defineProps({
  activityId: {
    type: [String, Number],
    required: true
  },
  currentUser: {
    type: String,
    default: ''
  }
})

const comments = ref([])
const newComment = ref('')
const loading = ref(false)
const submittingComment = ref(false)
const isExpanded = ref(true)

const fetchComments = async () => {
  loading.value = true
  try {
    const response = await getComments(props.activityId)
    comments.value = response.data || []
  } catch (error) {
    console.error('Failed to fetch comments:', error)
    Message.error('Failed to load comments')
  } finally {
    loading.value = false
  }
}

const submitComment = async () => {
  if (!newComment.value.trim()) return
  
  submittingComment.value = true
  try {
    const response = await addComment(props.activityId, newComment.value.trim())
    comments.value.unshift(response.data)
    newComment.value = ''
    Message.success('Comment posted successfully')
  } catch (error) {
    console.error('Failed to post comment:', error)
    Message.error('Failed to post comment')
  } finally {
    submittingComment.value = false
  }
}

const handleReply = async (commentId, content) => {
  try {
    const response = await replyToComment(commentId, content)
    // Find the parent comment and add the reply
    const parentComment = findCommentById(comments.value, commentId)
    if (parentComment) {
      if (!parentComment.replies) {
        parentComment.replies = []
      }
      parentComment.replies.push(response.data)
    }
    Message.success('Reply posted successfully')
  } catch (error) {
    console.error('Failed to post reply:', error)
    Message.error('Failed to post reply')
  }
}

const handleEdit = async (commentId, content) => {
  try {
    const response = await updateComment(commentId, content)
    // Update the comment in the list
    updateCommentInList(comments.value, commentId, response.data)
    Message.success('Comment updated successfully')
  } catch (error) {
    console.error('Failed to update comment:', error)
    Message.error('Failed to update comment')
  }
}

const handleDelete = async (commentId) => {
  try {
    await deleteComment(commentId)
    // Remove the comment from the list
    removeCommentFromList(comments.value, commentId)
    Message.success('Comment deleted successfully')
  } catch (error) {
    console.error('Failed to delete comment:', error)
    Message.error('Failed to delete comment')
  }
}

const findCommentById = (commentList, id) => {
  for (const comment of commentList) {
    if (comment.id === id) {
      return comment
    }
    if (comment.replies) {
      const found = findCommentById(comment.replies, id)
      if (found) return found
    }
  }
  return null
}

const updateCommentInList = (commentList, id, updatedComment) => {
  for (let i = 0; i < commentList.length; i++) {
    if (commentList[i].id === id) {
      commentList[i] = { ...commentList[i], ...updatedComment }
      return true
    }
    if (commentList[i].replies) {
      if (updateCommentInList(commentList[i].replies, id, updatedComment)) {
        return true
      }
    }
  }
  return false
}

const removeCommentFromList = (commentList, id) => {
  for (let i = 0; i < commentList.length; i++) {
    if (commentList[i].id === id) {
      commentList.splice(i, 1)
      return true
    }
    if (commentList[i].replies) {
      if (removeCommentFromList(commentList[i].replies, id)) {
        return true
      }
    }
  }
  return false
}

const toggleSection = () => {
  isExpanded.value = !isExpanded.value
}

onMounted(() => {
  fetchComments()
})
</script>

<style scoped>
.comments-section {
  margin-top: 32px;
  border: 1px solid #e5e6eb;
  border-radius: 12px;
  overflow: hidden;
}

.comments-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  background: #f7f8fa;
  border-bottom: 1px solid #e5e6eb;
}

.comments-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #1d2129;
}

.comments-content {
  padding: 20px;
}

.add-comment-form {
  margin-bottom: 24px;
}

.comment-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 12px;
}

.comments-list {
  min-height: 100px;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  color: #86909c;
}

.loading-state p {
  margin-top: 12px;
  font-size: 14px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  color: #86909c;
}

.empty-state .arco-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-state p {
  font-size: 14px;
  margin: 0;
}

.comment-items {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
</style>