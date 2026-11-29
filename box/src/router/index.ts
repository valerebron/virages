import { createRouter, createWebHistory } from 'vue-router'
import home from '../pages/home.vue'
import card from '../pages/card.vue'
import legacyCard from '../pages/legacyCard.vue'

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: home },
    { path: '/:id', component: card },
    { path: '/card/:id', component: legacyCard, props: true },
  ],
})
