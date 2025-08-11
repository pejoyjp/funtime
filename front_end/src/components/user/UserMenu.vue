<template>
    <a-space size="large">
        <a-dropdown @select="handleSelect">
            <a-button type="text">
                <template #icon>
                    <a-avatar :size="32">
                        {{ userInitials }}
                    </a-avatar>
                </template>
                {{ username }}
            </a-button>
            <template #content>
                <a-doption value="profile">
                    <template #icon>
                        <icon-user />
                    </template>
                    Profile
                </a-doption>
                <a-doption value="activities">
                    <template #icon>
                        <icon-heart />
                    </template>
                    My Activities
                </a-doption>
                <a-doption value="recommendations">
                    <template #icon>
                        <icon-fire />
                    </template>
                    Recommendations
                </a-doption>
                <a-doption value="logout">
                    <template #icon>
                        <icon-poweroff />
                    </template>
                    Logout
                </a-doption>
            </template>
        </a-dropdown>
    </a-space>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { IconUser, IconHeart, IconFire, IconPoweroff } from '@arco-design/web-vue/es/icon'
import { useAuthStore } from '../../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const username = computed(() => {
    return authStore.user?.username || authStore.user?.email || 'User'
})

const userInitials = computed(() => {
    if (authStore.user?.username) {
        return authStore.user.username.substring(0, 2).toUpperCase()
    }
    return 'U'
})

const handleSelect = (value) => {
    switch (value) {
        case 'profile':
            router.push('/profile')
            break
        case 'activities':
            router.push('/activities')
            break
        case 'recommendations':
            router.push('/recommendations')
            break
        case 'logout':
            authStore.logout()
            router.push('/login')
            break
        default:
            console.log('Unknown option selected')
    }
}
</script>

<style>
.arco-dropdown-open .arco-icon-down {
    transform: rotate(180deg);
}
</style>