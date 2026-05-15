import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

function getStorage(key: string): string {
  return localStorage.getItem(key) || ''
}

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string>(getStorage('token'))
  const userId = ref<number>(Number(getStorage('userId')) || 0)
  const userName = ref<string>(getStorage('userName'))
  const userRole = ref<string>(getStorage('userRole'))

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userRole.value === 'admin' || userRole.value === 'operator')

  function setAuth(data: { access_token: string; user: { id: number; name: string; role: string } }) {
    token.value = data.access_token
    userId.value = data.user.id
    userName.value = data.user.name
    userRole.value = data.user.role
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('userId', String(data.user.id))
    localStorage.setItem('userName', data.user.name)
    localStorage.setItem('userRole', data.user.role)
  }

  function clearAuth() {
    token.value = ''
    userId.value = 0
    userName.value = ''
    userRole.value = ''
    localStorage.removeItem('token')
    localStorage.removeItem('userId')
    localStorage.removeItem('userName')
    localStorage.removeItem('userRole')
  }

  return { token, userId, userName, userRole, isLoggedIn, isAdmin, setAuth, clearAuth }
})
