import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import { goBack, turnPage } from './native'
import router from './router'
import './style.css'

// Called by the Android app when its back button is pressed.
window.sosBack = goBack
// Called by it when a volume key is pressed in an open article.
window.sosTurn = turnPage

createApp(App).use(createPinia()).use(router).mount('#app')
