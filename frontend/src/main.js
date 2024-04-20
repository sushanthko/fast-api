import axios from 'axios'

import {createApp} from 'vue'
import App from './App.vue'

axios.defaults.withCredentials = true;
axios.defaults.baseURL = 'http://localhost:5000/';  // the FastAPI backend

const app = createApp(App);

app.mount('#app');
