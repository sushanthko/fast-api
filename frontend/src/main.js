// import './assets/main.css'
import 'bootstrap/dist/css/bootstrap.css'
import axios from 'axios'
import {createRouter, createWebHistory} from 'vue-router'

import { createApp } from 'vue'
import App from './App.vue'
import HelloWorld from "@/components/HelloWorld.vue"

axios.defaults.withCredentials = true;
axios.defaults.baseURL = 'http://localhost:5000/';  // the FastAPI backend

const routes = [
  {
    path: "/",
    name: "Home",
    component: HelloWorld,
  }
]

const router = createRouter({
    history:createWebHistory(),
    routes
})

createApp(App).use(router).mount('#app')
