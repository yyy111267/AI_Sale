import { createRouter, createWebHashHistory } from 'vue-router'
import MainLayout from '@/layouts/MainLayout.vue'
import Workbench from '@/pages/Workbench.vue'
import Dashboard from '@/pages/Dashboard.vue'
import Leads from '@/pages/Leads.vue'
import LeadDetail from '@/pages/LeadDetail.vue'
import Opportunities from '@/pages/Opportunities.vue'

// 定义路由配置
const routes = [
  {
    path: '/',
    component: MainLayout,
    children: [
      {
        path: '',
        name: 'workbench',
        component: Workbench
      },
      {
        path: 'dashboard',
        name: 'dashboard',
        component: Dashboard
      },
      {
        path: 'leads',
        name: 'leads',
        component: Leads
      },
      {
        path: 'leads/:id',
        name: 'lead-detail',
        component: LeadDetail
      },
      {
        path: 'opportunities',
        name: 'opportunities',
        component: Opportunities
      }
    ]
  },
  {
    path: '/about',
    name: 'about',
    component: {
      template: '<div class="text-center text-xl p-8">About Page - Coming Soon</div>',
    },
  },
]

// 创建路由实例
const router = createRouter({
  history: createWebHashHistory(),
  routes,
})

export default router
