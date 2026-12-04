import { createRouter, createWebHistory } from 'vue-router'
import BrowseView from '../views/BrowseView.vue'
import FeedView from '../views/FeedView.vue'
import LibraryView from '../views/LibraryView.vue'
import SettingsView from '../views/SettingsView.vue'
import WordsView from '../views/WordsView.vue'

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'feed', component: FeedView },
    { path: '/library', name: 'library', component: LibraryView },
    { path: '/browse', name: 'browse', component: BrowseView },
    { path: '/words', name: 'words', component: WordsView },
    { path: '/settings', name: 'settings', component: SettingsView },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})
