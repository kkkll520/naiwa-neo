<script setup lang="ts">
import { computed, ref } from 'vue'

type SearchResult = {
  id: number
  title: string
  description: string
  image: string
  category: string
}

const props = withDefaults(
  defineProps<{
    brand?: string
    placeholder?: string
    userName?: string
    searchResults?: SearchResult[]
    searchOpen?: boolean
    searching?: boolean
    searchError?: string
  }>(),
  {
    placeholder: '搜索',
    userName: '',
    searchResults: () => [],
    searchOpen: false,
    searching: false,
    searchError: '',
  },
)

const emit = defineEmits<{
  search: [keyword: string]
  closeSearch: []
  login: []
  register: []
  logout: []
}>()

const keyword = ref('')
const avatarInitial = computed(() => props.userName.trim().charAt(0).toUpperCase())

function onSearch() {
  emit('search', keyword.value.trim())
}
</script>

<template>
  <div class="nav-stage">
    <header class="nav">
      <div class="nav-top">
        <!-- Logo -->
        <a class="logo" href="/" @click.prevent>
          <svg class="logo-icon" viewBox="0 0 40 30" fill="none" aria-hidden="true">
            <path
              d="M12 24a8.5 8.5 0 0 1-1.9-16.8 10.5 10.5 0 0 1 20.4 1.6A7.8 7.8 0 0 1 28 24"
              stroke="url(#cloudGrad)"
              stroke-width="3"
              stroke-linecap="round"
            />
          </svg>
        </a>

        <!-- 导航链接 -->
        <a class="nav-link active" href="/">首页</a>

        <!-- 右侧操作区：贴右边缘 -->
        <div class="nav-operation">
          <!-- 搜索框 -->
          <div class="search-wrap">
            <div class="search">
              <svg class="search-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true">
                <path
                  d="M8 1.5 9.6 6.4 14.5 8 9.6 9.6 8 14.5 6.4 9.6 1.5 8 6.4 6.4Z"
                  fill="currentColor"
                />
              </svg>
              <input
                v-model="keyword"
                type="text"
                :placeholder="placeholder"
                aria-label="搜索"
                aria-controls="search-results"
                :aria-expanded="searchOpen"
                @keyup.enter="onSearch"
                @keydown.esc="emit('closeSearch')"
                @input="!keyword.trim() && emit('search', '')"
              />
              <button type="button" class="search-submit" aria-label="搜索" @click="onSearch">
                <svg viewBox="0 0 20 20" fill="none" aria-hidden="true">
                  <circle cx="9" cy="9" r="5.5" stroke="currentColor" stroke-width="1.6" />
                  <path d="m13.2 13.2 3.3 3.3" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" />
                </svg>
              </button>
            </div>

            <div v-if="searchOpen" id="search-results" class="search-results" role="region" aria-label="搜索结果">
              <div class="search-results-header">
                <span>搜索结果</span>
                <button type="button" aria-label="关闭搜索结果" @click="emit('closeSearch')">×</button>
              </div>
              <p v-if="searching" class="search-status">正在搜索…</p>
              <p v-else-if="searchError" class="search-status error" role="alert">{{ searchError }}</p>
              <ul v-else-if="searchResults.length" class="search-result-list">
                <li v-for="result in searchResults" :key="`${result.category}-${result.id}`">
                  <img :src="result.image" :alt="result.title" />
                  <div>
                    <strong>{{ result.title }}</strong>
                    <p>{{ result.description }}</p>
                  </div>
                </li>
              </ul>
              <p v-else class="search-status">没有找到相关内容</p>
            </div>
          </div>

          <button
            v-if="userName"
            type="button"
            class="user-avatar"
            :aria-label="`退出登录：${userName}`"
            :title="`点击退出登录：${userName}`"
            @click="emit('logout')"
          >
            {{ avatarInitial }}
          </button>
          <template v-else>
            <a class="nav-link" href="/api/Login" @click.prevent="emit('login')">登录</a>
            <a class="nav-link" href="/api/Register" @click.prevent="emit('register')">注册</a>
          </template>
        </div>
      </div>
    </header>
  </div>
</template>

<style scoped>
/* 和整个页面统一成暖灰白 */
.nav-stage {
  background: #f5f5f3;
}

.nav {
  position: relative;
  height: 62px;
  font-family: 'PingFang SC', 'Microsoft YaHei', system-ui, sans-serif;
}

.nav-top {
  position: relative;
  z-index: 1;
  height: 62px;
  display: flex;
  align-items: center;
  padding-left: 20px;
}

/* 官网导航文字：14px / 500 / #16181a */
.nav-link {
  position: relative; /* 给 ::after 下划线当定位参照 */
  font-size: 14px;
  font-weight: 500;
  color: #16181a;
  text-decoration: none;
  line-height: 62px;
  margin-right: 24px;
  white-space: nowrap;
  transition: color 0.15s;
}
.nav-link:hover,
.nav-link.active {
  color: #000000;
}

/* 下划线本体：固定宽度居中，和文字长短无关；平时缩成 0 看不见 */
.nav-link::after {
  content: '';
  position: absolute;
  left: 50%;             /* 线的左端先移到文字的水平中点 */
  bottom: 14px;
  width: 40px;           /* 固定线宽，所有链接都一样长 */
  height: 3px;
  border-radius: 999px;
  background: #000;
  transform: translateX(-50%) scaleX(0); /* 再往左回退自身一半，正好居中 */
  transition: transform 0.25s ease;
}
/* 悬停时展开；translateX(-50%) 必须一起写，否则线会歪到右边 */
.nav-link:hover::after {
  transform: translateX(-50%) scaleX(1);
}

.nav-operation {
  position: absolute;
  right: 0;
  top: 0;
  height: 100%;
  display: flex;
  align-items: center;
  white-space: nowrap;
  padding-right: 20px; /* 注册改成文字后，最右边留点空隙 */
}

/* 搜索框：280px 宽、38px 高、淡紫色边框 */
.search-wrap {
  position: relative;
  width: 280px;
  margin-right: 24px;
}
.search {
  display: flex;
  align-items: center;
  height: 38px;
  padding: 0 12px;
  background: #fff;
  border: 1px solid #d9dcff;
  border-radius: 2px;
  box-sizing: border-box;
  transition: border-color 0.15s;
}
.search:focus-within {
  border-color: #ad7bea;
}
.search-icon {
  width: 16px;
  height: 16px;
  color: #7f76ff;
  flex-shrink: 0;
}
.search input {
  flex: 1;
  min-width: 0;
  margin-left: 8px;
  border: none;
  outline: none;
  background: transparent;
  font-size: 14px;
  color: #7f76ff;
}
.search input::placeholder {
  color: #97a3b7;
}

/* 搜索结果沿用页面的暖灰白背景 */
.search-results {
  position: absolute;
  top: 46px;
  right: 0;
  z-index: 50;
  width: min(340px, calc(100vw - 32px));
  max-height: 380px;
  overflow-y: auto;
  border: 1px solid #e1e0dc;
  border-radius: 12px;
  background: #f5f5f3;
  box-shadow: 0 16px 36px rgb(0 0 0 / 0.14);
  white-space: normal;
}
.search-results-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 13px 14px 10px;
  color: #454542;
  font-size: 13px;
  font-weight: 500;
}
.search-results-header button {
  display: grid;
  place-items: center;
  width: 26px;
  height: 26px;
  padding: 0 0 2px;
  border: 0;
  border-radius: 50%;
  background: transparent;
  color: #777772;
  font-size: 20px;
  cursor: pointer;
}
.search-results-header button:hover {
  background: #e7e7e2;
}
.search-status {
  margin: 0;
  padding: 20px 14px 24px;
  color: #858580;
  text-align: center;
  font-size: 13px;
}
.search-status.error {
  color: #c54747;
}
.search-result-list {
  margin: 0;
  padding: 0 8px 8px;
  list-style: none;
}
.search-result-list li {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 9px;
  border-radius: 8px;
}
.search-result-list li:hover {
  background: #eaeae6;
}
.search-result-list img {
  width: 44px;
  height: 44px;
  flex-shrink: 0;
  border-radius: 7px;
  object-fit: cover;
}
.search-result-list li > div {
  min-width: 0;
}
.search-result-list strong {
  display: block;
  overflow: hidden;
  color: #20201f;
  font-size: 13px;
  font-weight: 500;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.search-result-list p {
  margin: 4px 0 0;
  overflow: hidden;
  color: #858580;
  font-size: 12px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 登录后只保留小头像，不额外占用导航空间 */
.user-avatar {
  display: grid;
  place-items: center;
  width: 34px;
  height: 34px;
  margin-right: 4px;
  padding: 0;
  border: 2px solid #fff;
  border-radius: 50%;
  background: #7f76ff;
  color: #fff;
  box-shadow: 0 2px 8px rgb(70 62 160 / 0.18);
  font-family: inherit;
  font-size: 14px;
  font-weight: 600;
  line-height: 1;
  user-select: none;
  cursor: pointer;
  transition: transform 0.15s, box-shadow 0.15s;
}
.user-avatar:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgb(70 62 160 / 0.24);
}
.user-avatar:focus-visible,
.search-results-header button:focus-visible {
  outline: 2px solid #7f76ff;
  outline-offset: 2px;
}

/* 右侧搜索按钮 */
.search-submit {
  display: grid;
  place-items: center;
  width: 26px;
  height: 26px;
  margin-right: -4px;
  padding: 0;
  border: 0;
  background: transparent;
  color: #7f76ff;
  cursor: pointer;
  transition: color 0.15s;
}
.search-submit:hover {
  color: #0052d9;
}
.search-submit svg {
  width: 16px;
  height: 16px;
}

</style>
