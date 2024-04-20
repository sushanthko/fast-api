import {createRouter, createWebHistory} from 'vue-router';
import Admin from '@/components/Admin.vue';
import Main from '@/components/Main.vue';

const routes = [
  {
    path: '/',
    name: 'Main',
    component: Main,
  },
  {
    path: '/admin',
    name: 'Admin',
    component: Admin
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router;