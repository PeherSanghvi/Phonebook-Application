import { createRouter, createWebHistory } from 'vue-router'
import ContactList from '@/views/ContactList.vue'
import ContactAdd from '@/views/ContactAdd.vue'
import ContactEdit from '@/views/ContactEdit.vue'
import NotFound from '@/views/NotFound.vue'

const routes = [
  {
    path: '/',
    name: 'ContactList',
    component: ContactList,
    meta: {
      title: 'Contacts - Phonebook',
    },
  },
  {
    path: '/add',
    name: 'ContactAdd',
    component: ContactAdd,
    meta: {
      title: 'Add Contact - Phonebook',
    },
  },
  {
    path: '/edit/:id',
    name: 'ContactEdit',
    component: ContactEdit,
    meta: {
      title: 'Edit Contact - Phonebook',
    },
    props: true,
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: NotFound,
    meta: {
      title: 'Page Not Found - Phonebook',
    },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

router.beforeEach((to, from, next) => {
  const title = to.meta?.title || 'Phonebook'
  document.title = title
  next()
})

export default router