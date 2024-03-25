import {createRouter, createWebHistory} from 'vue-router';
import Home from '@/components/Home.vue';
import Results from "@/components/Results.vue";
import Layers from "@/components/Layers.vue";

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
  },
  {
    path: '/results/:directory',
    name: 'Results',
    component: Results,
    props: true,
  },
  {
    path: '/results/:directory/:image',
    name: 'Layers',
    component: Layers,
    props: true,
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router;