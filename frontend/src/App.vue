<script setup lang="ts">
import { onMounted, ref } from 'vue'
import NavBar from './components/NavBar.vue'
import AuthModal from './components/AuthModal.vue'
import CardShowcase from './components/CardShowcase.vue'
import CardGrid from './components/CardGrid.vue'

type AuthMode = 'login' | 'register'
type SearchResult = {
  id: number
  title: string
  description: string
  image: string
  category: string
}
type SearchResponse = { msg?: string; results?: SearchResult[] }

const authModalOpen = ref(false)
const authMode = ref<AuthMode>('login')
const currentUser = ref('')
const searchResults = ref<SearchResult[]>([])
const searchOpen = ref(false)
const searching = ref(false)
const searchError = ref('')

let searchRequestId = 0
let searchController: AbortController | null = null

onMounted(async () => {
  try {
    const response = await fetch('/api/auth/status', { credentials: 'include' })
    if (!response.ok) return
    const data = await response.json()
    currentUser.value = data.authenticated ? data.user?.username || '' : ''
  } catch {
    currentUser.value = ''
  }
})

function openAuth(mode: AuthMode) {
  closeSearch()
  authMode.value = mode
  authModalOpen.value = true
}

function onAuthenticated(username: string) {
  currentUser.value = username
  authModalOpen.value = false
}

async function onLogout() {
  try {
    const response = await fetch('/api/logout', {
      method: 'POST',
      credentials: 'include',
    })
    if (!response.ok) throw new Error('退出失败')
    currentUser.value = ''
  } catch (error) {
    console.error('退出登录失败：', error)
  }
}

function closeSearch() {
  searchRequestId += 1
  searchController?.abort()
  searchController = null
  searchOpen.value = false
  searching.value = false
  searchError.value = ''
}

async function onSearch(keyword: string) {
  const requestId = ++searchRequestId
  searchController?.abort()
  searchError.value = ''

  if (!keyword) {
    searchResults.value = []
    searchOpen.value = false
    searching.value = false
    searchController = null
    return
  }

  const controller = new AbortController()
  searchController = controller
  searchOpen.value = true
  searching.value = true

  try {
    const response = await fetch('/api/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({ keyword }),
      signal: controller.signal,
    })
    const data = (await response.json().catch(() => ({}))) as SearchResponse
    if (!response.ok) throw new Error(data.msg || '搜索失败，请稍后重试')
    if (requestId !== searchRequestId) return

    searchResults.value = Array.isArray(data.results) ? data.results : []
  } catch (error) {
    if (requestId !== searchRequestId || (error instanceof DOMException && error.name === 'AbortError')) return
    searchResults.value = []
    searchError.value = error instanceof TypeError ? '无法连接搜索服务，请检查后端是否启动' : error instanceof Error ? error.message : '搜索失败，请稍后重试'
  } finally {
    if (requestId === searchRequestId) {
      searching.value = false
      searchController = null
    }
  }
}

/* ---------- 卡片数据 ---------- */
type Card = { src: string; title: string; subtitle: string; tone: string }

const gridCards = [
  { id: 1, image: '1.png', title: '奶娃', description: '点开后看到的简介' },
  { id: 2, image: '5.png', title: '哈哈哈', description: '点开后看到的简介' },
  { id: 3, image: '7.png', title: '不知道写啥了', description: '点开后看到的简介' },
  { id: 4, image: '8.png', title: '哈哈哈', description: '点开后看到的简介' },
  { id: 5, image: '9.png', title: '哈哈哈', description: '点开后看到的简介' },
  { id: 6, image: '10.png', title: '哈哈哈', description: '点开后看到的简介' },
  { id: 7, image: '11.png', title: '哈哈哈', description: '点开后看到的简介' },
  { id: 8, image: '13.png', title: '哈哈哈', description: '点开后看到的简介' },
  { id: 9, image: '12.png', title: '哈哈哈', description: '点开后看到的简介' },
  { id: 10, image: '14.png', title: '哈哈哈', description: '点开后看到的简介' },
  { id: 11, image: '15.png', title: '哈哈哈', description: '点开后看到的简介' },
  { id: 12, image: '16.png', title: '哈哈哈', description: '点开后看到的简介' },
  { id: 13, image: '17.png', title: '哈哈哈', description: '点开后看到的简介' },
  { id: 14, image: '18.png', title: '哈哈哈', description: '点开后看到的简介' },
  { id: 15, image: '19.jpg', title: '哈哈哈', description: '点开后看到的简介' },
  { id: 16, image: '20.jpg', title: '哈哈哈', description: '点开后看到的简介' },
]

const cards = ref<Card[]>([
  { title: '哈利波特', subtitle: '？？？？？', tone: '#e86a4a', src: '2.png' },
  { title: '点赞', subtitle: '？？？', tone: '#2c3675', src: '21.jpg' },
  { title: '洛丽塔', subtitle: '？？？？', tone: '#353294', src: '22.jpg' },
  { title: '抱枕', subtitle: '？？？', tone: '#417744', src: '23.jpg' },
  { title: '蓝熊', subtitle: '？', tone: '#2a794a', src: '24.jpg' },
])

const index = ref(0)
</script>

<template>
  <NavBar
    :user-name="currentUser"
    :search-results="searchResults"
    :search-open="searchOpen"
    :searching="searching"
    :search-error="searchError"
    @search="onSearch"
    @close-search="closeSearch"
    @login="openAuth('login')"
    @register="openAuth('register')"
    @logout="onLogout"
  />
  <CardShowcase :cards="cards" v-model="index" layout="coverflow" :aspect-ratio="1.5" style="height: 540px" />
  <CardGrid :cards="gridCards" />
  <AuthModal
    v-model:mode="authMode"
    :open="authModalOpen"
    @close="authModalOpen = false"
    @success="onAuthenticated"
  />
</template>

<style>
body {
  margin: 0;
  background: #f5f5f3;
}
</style>
