<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'

type AuthMode = 'login' | 'register'
type ApiResponse = { msg?: string; message?: string }

const props = defineProps<{
  open: boolean
  mode: AuthMode
}>()

const emit = defineEmits<{
  close: []
  'update:mode': [mode: AuthMode]
  success: [username: string]
}>()

const username = ref('')
const password = ref('')
const confirmPassword = ref('')
const errorMessage = ref('')
const noticeMessage = ref('')
const isSubmitting = ref(false)
const accountInput = ref<HTMLInputElement | null>(null)
const dialog = ref<HTMLElement | null>(null)

const isLogin = computed(() => props.mode === 'login')
const title = computed(() => (isLogin.value ? '欢迎回来' : '创建账号'))
const subtitle = computed(() => (isLogin.value ? '登录后继续浏览精彩内容' : '注册一个新账号，开始使用'))

let submissionId = 0
let activeController: AbortController | null = null
let previouslyFocused: HTMLElement | null = null

watch(
  () => props.open,
  async (open) => {
    if (open) {
      previouslyFocused = document.activeElement as HTMLElement | null
      username.value = ''
      password.value = ''
      confirmPassword.value = ''
      errorMessage.value = ''
      noticeMessage.value = ''
      await nextTick()
      accountInput.value?.focus()
      return
    }

    submissionId += 1
    activeController?.abort()
    activeController = null
    isSubmitting.value = false
    password.value = ''
    confirmPassword.value = ''
    await nextTick()
    if (previouslyFocused?.isConnected) previouslyFocused.focus()
  },
  { immediate: true },
)

watch(
  () => props.mode,
  async () => {
    if (!props.open) return
    errorMessage.value = ''
    password.value = ''
    confirmPassword.value = ''
    await nextTick()
    accountInput.value?.focus()
  },
)

onBeforeUnmount(() => {
  submissionId += 1
  activeController?.abort()
})

function changeMode(mode: AuthMode) {
  if (mode === props.mode || isSubmitting.value) return
  noticeMessage.value = ''
  emit('update:mode', mode)
}

function close() {
  emit('close')
}

function onDialogKeydown(event: KeyboardEvent) {
  if (event.key === 'Escape') {
    event.preventDefault()
    close()
    return
  }

  if (event.key !== 'Tab' || !dialog.value) return
  const focusable = Array.from(
    dialog.value.querySelectorAll<HTMLElement>(
      'button:not([disabled]), input:not([disabled]), [href], [tabindex]:not([tabindex="-1"])',
    ),
  )
  if (!focusable.length) return

  const first = focusable[0]
  const last = focusable[focusable.length - 1]
  if (!first || !last) return
  if (event.shiftKey && document.activeElement === first) {
    event.preventDefault()
    last.focus()
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault()
    first.focus()
  }
}

async function submit() {
  if (isSubmitting.value) return

  const account = username.value.trim()
  errorMessage.value = ''
  noticeMessage.value = ''

  if (!account || !password.value) {
    errorMessage.value = '请输入账号和密码'
    return
  }
  if (!isLogin.value && (account.length < 2 || account.length > 30)) {
    errorMessage.value = '账号长度需要为 2～30 个字符'
    return
  }
  if (!isLogin.value && (password.value.length < 8 || password.value.length > 72)) {
    errorMessage.value = '密码长度需要为 8～72 个字符'
    return
  }
  if (!isLogin.value && password.value !== confirmPassword.value) {
    errorMessage.value = '两次输入的密码不一致'
    return
  }

  const currentSubmission = ++submissionId
  const controller = new AbortController()
  activeController = controller
  isSubmitting.value = true

  try {
    const response = await fetch(isLogin.value ? '/api/Login' : '/api/Register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({ username: account, password: password.value }),
      signal: controller.signal,
    })
    const data = (await response.json().catch(() => ({}))) as ApiResponse

    if (!response.ok) {
      throw new Error(data.message || data.msg || `${isLogin.value ? '登录' : '注册'}失败，请稍后重试`)
    }
    if (currentSubmission !== submissionId || !props.open) return

    if (isLogin.value) {
      emit('success', account)
    } else {
      noticeMessage.value = '注册成功，请使用新账号登录'
      password.value = ''
      confirmPassword.value = ''
      emit('update:mode', 'login')
    }
  } catch (error) {
    if (currentSubmission !== submissionId || (error instanceof DOMException && error.name === 'AbortError')) return
    errorMessage.value = error instanceof TypeError ? '网络连接失败，请检查后端是否启动' : error instanceof Error ? error.message : '请求失败，请稍后重试'
  } finally {
    if (currentSubmission === submissionId) {
      isSubmitting.value = false
      activeController = null
    }
  }
}
</script>

<template>
  <Teleport to="body">
    <Transition name="auth">
      <div v-if="open" class="auth-backdrop" @click.self="close">
        <section
          ref="dialog"
          class="auth-dialog"
          role="dialog"
          aria-modal="true"
          aria-labelledby="auth-title"
          @keydown="onDialogKeydown"
        >
          <button type="button" class="auth-close" aria-label="关闭弹窗" @click="close">×</button>

          <div class="auth-heading">
            <h2 id="auth-title">{{ title }}</h2>
            <p>{{ subtitle }}</p>
          </div>

          <div class="auth-tabs" aria-label="认证方式">
            <button
              type="button"
              :class="{ active: mode === 'login' }"
              :aria-pressed="mode === 'login'"
              :disabled="isSubmitting"
              @click="changeMode('login')"
            >
              登录
            </button>
            <button
              type="button"
              :class="{ active: mode === 'register' }"
              :aria-pressed="mode === 'register'"
              :disabled="isSubmitting"
              @click="changeMode('register')"
            >
              注册
            </button>
          </div>

          <form class="auth-form" @submit.prevent="submit">
            <label class="auth-field">
              <span>账号</span>
              <input
                ref="accountInput"
                v-model="username"
                type="text"
                name="username"
                autocomplete="username"
                autocapitalize="none"
                spellcheck="false"
                placeholder="请输入账号"
                required
                :disabled="isSubmitting"
              />
            </label>

            <label class="auth-field">
              <span>密码</span>
              <input
                v-model="password"
                type="password"
                name="password"
                :autocomplete="mode === 'login' ? 'current-password' : 'new-password'"
                :placeholder="mode === 'login' ? '请输入密码' : '请设置 8～72 位密码'"
                required
                :disabled="isSubmitting"
              />
            </label>

            <label v-if="mode === 'register'" class="auth-field">
              <span>确认密码</span>
              <input
                v-model="confirmPassword"
                type="password"
                name="confirmPassword"
                autocomplete="new-password"
                placeholder="请再次输入密码"
                required
                :disabled="isSubmitting"
              />
            </label>

            <p v-if="errorMessage" class="auth-message error" role="alert">{{ errorMessage }}</p>
            <p v-if="noticeMessage" class="auth-message notice" role="status">{{ noticeMessage }}</p>

            <button class="auth-submit" type="submit" :disabled="isSubmitting" :aria-busy="isSubmitting">
              {{ isSubmitting ? '请稍候…' : mode === 'login' ? '登录' : '注册' }}
            </button>
          </form>

          <p class="auth-switch">
            {{ mode === 'login' ? '还没有账号？' : '已有账号？' }}
            <button
              type="button"
              :disabled="isSubmitting"
              @click="changeMode(mode === 'login' ? 'register' : 'login')"
            >
              {{ mode === 'login' ? '立即注册' : '返回登录' }}
            </button>
          </p>
        </section>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.auth-backdrop {
  position: fixed;
  inset: 0;
  z-index: 2000;
  display: grid;
  place-items: center;
  padding: 24px;
  background: rgb(22 24 26 / 0.32);
  backdrop-filter: blur(4px);
  font-family: 'PingFang SC', 'Microsoft YaHei', system-ui, sans-serif;
}

.auth-dialog {
  position: relative;
  width: min(400px, 100%);
  max-height: calc(100vh - 48px);
  overflow-y: auto;
  padding: 32px;
  border: 1px solid #e4e3df;
  border-radius: 16px;
  background: #f5f5f3;
  color: #16181a;
  box-shadow: 0 24px 64px rgb(0 0 0 / 0.16);
}

.auth-close {
  position: absolute;
  top: 14px;
  right: 14px;
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  padding: 0 0 2px;
  border: 0;
  border-radius: 50%;
  background: transparent;
  color: #6d6d6a;
  font-size: 24px;
  line-height: 1;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
}
.auth-close:hover {
  background: #e9e9e5;
  color: #16181a;
}

.auth-heading h2 {
  margin: 0;
  font-size: 25px;
  font-weight: 600;
  letter-spacing: 0.02em;
}
.auth-heading p {
  margin: 8px 0 0;
  color: #7a7a76;
  font-size: 14px;
  line-height: 1.6;
}

.auth-tabs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4px;
  margin: 26px 0 24px;
  padding: 4px;
  border-radius: 10px;
  background: #e9e9e5;
}
.auth-tabs button {
  height: 36px;
  border: 0;
  border-radius: 7px;
  background: transparent;
  color: #74746f;
  font-size: 14px;
  cursor: pointer;
  transition: background 0.15s, color 0.15s, box-shadow 0.15s;
}
.auth-tabs button.active {
  background: #f5f5f3;
  color: #16181a;
  font-weight: 500;
  box-shadow: 0 1px 4px rgb(0 0 0 / 0.08);
}

.auth-form {
  display: grid;
  gap: 17px;
}
.auth-field {
  display: grid;
  gap: 8px;
}
.auth-field > span {
  color: #454542;
  font-size: 13px;
  font-weight: 500;
}
.auth-field input {
  width: 100%;
  height: 42px;
  padding: 0 12px;
  border: 1px solid #dcdde8;
  border-radius: 8px;
  outline: none;
  background: #fff;
  color: #16181a;
  font: inherit;
  font-size: 14px;
  box-sizing: border-box;
  transition: border-color 0.15s, box-shadow 0.15s;
}
.auth-field input::placeholder {
  color: #a1a19c;
}
.auth-field input:focus {
  border-color: #7f76ff;
  box-shadow: 0 0 0 3px rgb(127 118 255 / 0.12);
}

.auth-message {
  margin: -3px 0 0;
  font-size: 13px;
  line-height: 1.5;
}
.auth-message.error {
  color: #c54747;
}
.auth-message.notice {
  color: #477752;
}

.auth-submit {
  width: 100%;
  height: 42px;
  margin-top: 3px;
  border: 0;
  border-radius: 8px;
  background: #16181a;
  color: #fff;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.15s, transform 0.15s;
}
.auth-submit:hover:not(:disabled) {
  background: #7f76ff;
}
.auth-submit:active:not(:disabled) {
  transform: translateY(1px);
}

.auth-switch {
  margin: 22px 0 0;
  color: #7a7a76;
  text-align: center;
  font-size: 13px;
}
.auth-switch button {
  padding: 0;
  border: 0;
  background: transparent;
  color: #655bd8;
  font: inherit;
  cursor: pointer;
}
.auth-switch button:hover:not(:disabled) {
  text-decoration: underline;
}

.auth-close:focus-visible,
.auth-tabs button:focus-visible,
.auth-submit:focus-visible,
.auth-switch button:focus-visible {
  outline: 2px solid #7f76ff;
  outline-offset: 2px;
}
button:disabled,
input:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.auth-enter-active,
.auth-leave-active {
  transition: opacity 0.18s ease;
}
.auth-enter-active .auth-dialog,
.auth-leave-active .auth-dialog {
  transition: transform 0.18s ease;
}
.auth-enter-from,
.auth-leave-to {
  opacity: 0;
}
.auth-enter-from .auth-dialog,
.auth-leave-to .auth-dialog {
  transform: translateY(8px) scale(0.98);
}

@media (max-width: 480px) {
  .auth-backdrop {
    padding: 16px;
  }
  .auth-dialog {
    max-height: calc(100vh - 32px);
    padding: 28px 22px 24px;
    border-radius: 14px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .auth-backdrop,
  .auth-dialog,
  .auth-close,
  .auth-tabs button,
  .auth-field input,
  .auth-submit {
    transition-duration: 0.01ms !important;
  }
}
</style>
