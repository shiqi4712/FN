import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/LoginView.vue'),
    },
    {
      path: '/teacher/stage-select',
      name: 'StageSelect',
      component: () => import('@/views/teacher/StageSelectView.vue'),
      meta: { requiresAuth: true, role: 'teacher' },
    },
    {
      path: '/teacher/objection-input',
      name: 'ObjectionInput',
      component: () => import('@/views/teacher/ObjectionInputView.vue'),
      meta: { requiresAuth: true, role: 'teacher' },
    },
    {
      path: '/teacher/recommend',
      name: 'ScriptRecommend',
      component: () => import('@/views/teacher/ScriptRecommendView.vue'),
      meta: { requiresAuth: true, role: 'teacher' },
    },
    {
      path: '/teacher/missing-apply',
      name: 'MissingApply',
      component: () => import('@/views/teacher/MissingApplyView.vue'),
      meta: { requiresAuth: true, role: 'teacher' },
    },
    {
      path: '/teacher/script-apply',
      name: 'ScriptApply',
      component: () => import('@/views/teacher/ScriptApplyView.vue'),
      meta: { requiresAuth: true, role: 'teacher' },
    },
    {
      path: '/admin',
      component: () => import('@/views/admin/AdminLayout.vue'),
      meta: { requiresAuth: true, role: 'admin' },
      children: [
        {
          path: 'teachers',
          name: 'TeacherManage',
          component: () => import('@/views/admin/TeacherManageView.vue'),
        },
        {
          path: 'scripts',
          name: 'ScriptManage',
          component: () => import('@/views/admin/ScriptManageView.vue'),
        },
        {
          path: 'review',
          name: 'Review',
          component: () => import('@/views/admin/ReviewView.vue'),
        },
        {
          path: 'dashboard',
          name: 'Dashboard',
          component: () => import('@/views/admin/DashboardView.vue'),
        },
      ],
    },
    {
      path: '/',
      redirect: '/login',
    },
  ],
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  if (to.meta.requiresAuth && !authStore.token) {
    next('/login')
  } else if (to.meta.role === 'admin' && authStore.userRole !== 'admin' && authStore.userRole !== 'operator') {
    next('/teacher/stage-select')
  } else {
    next()
  }
})

export default router
