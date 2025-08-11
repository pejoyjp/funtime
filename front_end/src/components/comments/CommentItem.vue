<template>
  <div class="comment-item">
    <div class="comment-header">
      <div class="comment-avatar">
        <a-avatar :size="32">
          {{ comment.user.charAt(0).toUpperCase() }}
        </a-avatar>
      </div>
      <div class="comment-meta">
        <span class="comment-author">{{ comment.user }}</span>
        <span class="comment-time">{{ formatDate(comment.created_at) }}</span>
      </div>
      <div class="comment-actions" v-if="canEditComment">
        <a-dropdown>
          <a-button type="text" size="small">
            <template #icon>
              <icon-more />
            </template>
          </a-button>
          <template #content>
            <a-doption @click="startEdit" v-if="isOwnComment">
              <template #icon>
                <icon-edit />
              </template>
              Edit
            </a-doption>
            <a-doption @click="confirmDelete" v-if="isOwnComment">
              <template #icon>
                <icon-delete />
              </template>
              Delete
            </a-doption>
          </template>
        </a-dropdown>
      </div>
    </div>

    <div class="comment-content">
      <div v-if="!isEditing" class="comment-text">
        {{ comment.content }}
      </div>
      <div v-else class="comment-edit-form">
        <a-textarea
          v-model="editContent"
          :auto-size="{ minRows: 2, maxRows: 6 }"
          :max-length="500"
          show-word-limit
        />
        <div class="edit-actions">
          <a-button size="small" @click="cancelEdit">Cancel</a-button>
          <a-button 
            type="primary" 
            size="small" 
            @click="submitEdit"
            :loading="editing"
            :disabled="!editContent.trim()"
          >
            Update
          </a-button>
        </div>
      </div>
    </div>

    <div class="comment-footer">
      <a-button 
        type="text" 
        size="small" 
        @click="toggleReply"
        v-if="!comment.parent"
      >
        <template #icon>
          <icon-message />
        </template>
        Reply
      </a-button>
    </div>

    <!-- Reply Form -->
    <div v-if="showReplyForm" class="reply-form">
      <a-textarea
        v-model="replyContent"
        placeholder="Write a reply..."
        :auto-size="{ minRows: 2, maxRows: 4 }"
        :max-length="500"
        show-word-limit
      />
      <div class="reply-actions">
        <a-button size="small" @click="cancelReply">Cancel</a-button>
        <a-button 
          type="primary" 
          size="small" 
          @click="submitReply"
          :loading="replying"
          :disabled="!replyContent.trim()"
        >
          Reply
        </a-button>
      </div>
    </div>

    <!-- Replies -->
    <div v-if="comment.replies && comment.replies.length > 0" class="replies">
      <CommentItem
        v-for="reply in comment.replies"
        :key="reply.id"
        :comment="reply"
        :current-user="currentUser"
        @reply="$emit('reply', $event)"
        @edit="$emit('edit', $event)"
        @delete="$emit('delete', $event)"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { 
  IconMore, 
  IconEdit, 
  IconDelete, 
  IconMessage 
} from '@arco-design/web-vue/es/icon'
import { Modal } from '@arco-design/web-vue'

const props = defineProps({
  comment: {
    type: Object,
    required: true
  },
  currentUser: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['reply', 'edit', 'delete'])

const isEditing = ref(false)
const editContent = ref('')
const editing = ref(false)
const showReplyForm = ref(false)
const replyContent = ref('')
const replying = ref(false)

const isOwnComment = computed(() => {
  return props.comment.user === props.currentUser
})

const canEditComment = computed(() => {
  return isOwnComment.value
})

const formatDate = (dateString) => {
  const date = new Date(dateString)
  const now = new Date()
  const diff = now - date
  
  const minutes = Math.floor(diff / (1000 * 60))
  const hours = Math.floor(diff / (1000 * 60 * 60))
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  
  if (minutes < 1) return 'Just now'
  if (minutes < 60) return `${minutes}m ago`
  if (hours < 24) return `${hours}h ago`
  if (days < 7) return `${days}d ago`
  
  return date.toLocaleDateString()
}

const startEdit = () => {
  isEditing.value = true
  editContent.value = props.comment.content
}

const cancelEdit = () => {
  isEditing.value = false
  editContent.value = ''
}

const submitEdit = async () => {
  if (!editContent.value.trim()) return
  
  editing.value = true
  try {
    await emit('edit', props.comment.id, editContent.value.trim())
    isEditing.value = false
    editContent.value = ''
  } catch (error) {
    console.error('Failed to edit comment:', error)
  } finally {
    editing.value = false
  }
}

const confirmDelete = () => {
  Modal.confirm({
    title: 'Delete Comment',
    content: 'Are you sure you want to delete this comment? This action cannot be undone.',
    okText: 'Delete',
    cancelText: 'Cancel',
    onOk: () => {
      emit('delete', props.comment.id)
    }
  })
}

const toggleReply = () => {
  showReplyForm.value = !showReplyForm.value
  if (!showReplyForm.value) {
    replyContent.value = ''
  }
}

const cancelReply = () => {
  showReplyForm.value = false
  replyContent.value = ''
}

const submitReply = async () => {
  if (!replyContent.value.trim()) return
  
  replying.value = true
  try {
    await emit('reply', props.comment.id, replyContent.value.trim())
    showReplyForm.value = false
    replyContent.value = ''
  } catch (error) {
    console.error('Failed to post reply:', error)
  } finally {
    replying.value = false
  }
}
</script>

<style scoped>
.comment-item {
  padding: 16px;
  background: white;
  border-radius: 8px;
  border: 1px solid #e5e6eb;
}

.comment-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.comment-avatar {
  flex-shrink: 0;
}

.comment-meta {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.comment-author {
  font-size: 14px;
  font-weight: 600;
  color: #1d2129;
}

.comment-time {
  font-size: 12px;
  color: #86909c;
}

.comment-actions {
  flex-shrink: 0;
}

.comment-content {
  margin-bottom: 12px;
}

.comment-text {
  font-size: 14px;
  line-height: 1.5;
  color: #4e5969;
  white-space: pre-wrap;
}

.comment-edit-form {
  margin-bottom: 12px;
}

.edit-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
  margin-top: 8px;
}

.comment-footer {
  display: flex;
  align-items: center;
  gap: 16px;
}

.reply-form {
  margin-top: 16px;
  padding: 12px;
  background: #f7f8fa;
  border-radius: 6px;
}

.reply-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
  margin-top: 8px;
}

.replies {
  margin-top: 16px;
  padding-left: 44px;
  border-left: 2px solid #e5e6eb;
}

.replies .comment-item {
  background: #f7f8fa;
  border-color: #e5e6eb;
}

.replies .comment-item:not(:last-child) {
  margin-bottom: 12px;
}

@media (max-width: 768px) {
  .comment-item {
    padding: 12px;
  }
  
  .replies {
    padding-left: 24px;
  }
}
</style>