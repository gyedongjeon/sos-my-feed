import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import { goBack } from './native'
import router from './router'
import './style.css'

// Called by the Android app when its back button is pressed.
window.sosBack = goBack

createApp(App).use(createPinia()).use(router).mount('#app')
