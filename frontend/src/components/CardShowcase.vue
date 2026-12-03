<!--
  CardShowcase.vue — 卡片展示动画组件（Vue 3，<script setup>，无第三方依赖）

  四种排列：封面流 / 扇形 / 层叠 / 网格，切换时每张卡片带着错开的延迟平滑变形。
  当前卡片会跟着鼠标轻微倾斜、泛光；背景会染上当前卡片的主色。
  操作：点击卡片、左右键、拖动 / 滑动、滚轮。卡片默认横版（3:2）。

  用法：
    <CardShowcase :cards="cards" v-model="index" layout="coverflow" style="height: 100vh" />

    cards: [{ src: '图片地址', title: '标题', subtitle: '一句话说明', tone: '#e86a4a' }]
      tone 是这张卡片的主色（用来染背景），不写会用默认紫。
    layout: 'coverflow' | 'fan' | 'stack' | 'grid'   只能通过代码设置，页面上没有切换按钮

  组件高度由父元素决定，所以要给父元素或组件一个高度。
-->
<template>
  <section
    ref="root"
    class="cs"
    :class="`cs--${layoutKey}`"
    :style="{ '--tone': tone, '--inv': inv }"
    tabindex="0"
    aria-roledescription="carousel"
    aria-label="卡片展示"
    @keydown.left.prevent="go(-1)"
    @keydown.right.prevent="go(1)"
    @keydown.home.prevent="select(0)"
    @keydown.end.prevent="select(n - 1)"
  >
    <!-----@wheel.passive="wheel"-->
    <div
      ref="stage"
      class="cs__stage"
      @pointerdown="down"
      @pointermove="move"
      @pointerup="up"
      @pointercancel="up"
      @pointerleave="tilt = null"
    >
      <div
        v-for="(c, i) in cards"
        :key="i"
        class="cs__slot"
        :class="{ 'is-active': i === active }"
        role="button"
        :aria-label="c.title || `第 ${i + 1} 张`"
        :aria-current="i === active"
        :style="slotStyle(i)"
        @click="click(i)"
      >
        <div class="cs__tilt" :style="i === active ? tiltStyle : null">
          <img class="cs__img" :src="c.src" :alt="c.title || ''" draggable="false" />
          <span class="cs__label">{{ c.title }}</span>
          <span class="cs__sheen" />
        </div>
      </div>
    </div>

    <footer class="cs__dock">
      <Transition name="cap" mode="out-in">
        <div :key="active" class="cs__cap">
          <h2>{{ cards[active] && cards[active].title }}</h2>
          <p>{{ cards[active] && cards[active].subtitle }}</p>
        </div>
      </Transition>

    </footer>
  </section>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'

const props = defineProps({
  cards: { type: Array, default: () => [] },
  modelValue: { type: Number, default: 0 },
  layout: { type: String, default: 'coverflow' },
  /** 宽 / 高，默认横版 3:2 */
  aspectRatio: { type: Number, default: 3 / 2 },
})
const emit = defineEmits(['update:modelValue', 'select'])

const root = ref(null)
const stage = ref(null)
const size = ref({ w: 0, h: 0 })
const active = ref(props.modelValue)
const layoutKey = ref(props.layout)
const tilt = ref(null)

watch(() => props.modelValue, (v) => (active.value = v))
watch(() => props.layout, (v) => (layoutKey.value = v))

const n = computed(() => props.cards.length)
const tone = computed(() => (props.cards[active.value] && props.cards[active.value].tone) || '#8a84e8')

/* ---------- 选择 / 切换 ---------- */
function select(i) {
  if (!n.value) return
  active.value = ((i % n.value) + n.value) % n.value
  emit('update:modelValue', active.value)
}
const go = (d) => select(active.value + d)
function click(i) {
  if (suppress) return
  if (i === active.value) {
    // 层叠里点最上面一张 = 翻到下一张；其它排列里只通知外部
    if (layoutKey.value === 'stack') go(1)
    else emit('select', i)
  } else select(i)
}

/* ---------- 几何：每种排列算出每张卡片的位置 ---------- */
// 把相对位置折到 [-n/2, n/2]，这样首尾相接时走最短的路
function wrap(d) {
  const m = n.value
  d = ((d % m) + m) % m
  return d > m / 2 ? d - m : d
}

const cw = computed(() => {
  const { w, h } = size.value
  return Math.max(180, Math.min(w * 0.56, h * 0.8 * props.aspectRatio, 800))
})
const ch = computed(() => cw.value / props.aspectRatio)

const grid = computed(() => {
  const { w, h } = size.value
  const m = n.value || 1
  const gap = 16
  const pad = 24
  let best = { gw: 0, cols: 1, rows: m }
  for (let c = 1; c <= m; c++) {
    const r = Math.ceil(m / c)
    const gw = Math.min((w - pad * 2 - gap * (c - 1)) / c, ((h - pad * 2 - gap * (r - 1)) / r) * props.aspectRatio)
    if (gw > best.gw) best = { gw, cols: c, rows: r }
  }
  return { ...best, gh: best.gw / props.aspectRatio, gap }
})

// 网格里卡片被缩小了，标签要反向放大才读得出来
const inv = computed(() => (layoutKey.value === 'grid' && grid.value.gw ? (cw.value / grid.value.gw).toFixed(3) : 1))

function pose(i) {
  const c = cw.value
  const { h } = size.value
  const p = { x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0, s: 1, o: 1, zi: 0 }
  const m = n.value

  if (layoutKey.value === 'coverflow') {
    const d = wrap(i - active.value)
    const a = Math.abs(d)
    const sg = Math.sign(d)
    p.x = a === 0 ? 0 : sg * (c * 0.62 + (a - 1) * c * 0.24)
    p.z = a === 0 ? 60 : -140 - a * 60
    p.ry = -sg * Math.min(a, 1) * 50
    p.o = a > 3 ? 0 : 1 - a * 0.14
    p.zi = 100 - a
  } else if (layoutKey.value === 'fan') {
    const d = wrap(i - active.value)
    const a = Math.abs(d)
    const th = Math.max(-62, Math.min(62, d * 12))
    const r = (th * Math.PI) / 180
    const R = c * 1.5
    p.x = Math.sin(r) * R * 0.95
    p.y = (1 - Math.cos(r)) * R * 0.62 + (a === 0 ? -h * 0.03 : h * 0.04)
    p.rz = th
    p.s = a === 0 ? 1.04 : 0.96
    p.o = a > 5 ? 0 : 1
    p.zi = 100 - a
  } else if (layoutKey.value === 'stack') {
    const d = (((i - active.value) % m) + m) % m
    p.x = d * 16
    p.y = -d * 12
    p.z = -d * 40
    p.rz = d === 0 ? 0 : (((i * 53) % 9) - 4) * 1.1
    p.s = 1 - d * 0.04
    p.o = d > 4 ? 0 : 1 - d * 0.12
    p.zi = 100 - d
  } else {
    const g = grid.value
    const row = Math.floor(i / g.cols)
    const inLast = row === g.rows - 1 ? m - row * g.cols : g.cols
    const col = (i % g.cols) + (g.cols - inLast) / 2
    p.x = (col - (g.cols - 1) / 2) * (g.gw + g.gap)
    p.y = (row - (g.rows - 1) / 2) * (g.gh + g.gap)
    p.s = (g.gw / c) * (i === active.value ? 1.05 : 1)
    p.zi = i === active.value ? 10 : 1
  }
  return p
}

function slotStyle(i) {
  const p = pose(i)
  const a = Math.min(Math.abs(wrap(i - active.value)), 6)
  return {
    width: cw.value + 'px',
    height: ch.value + 'px',
    marginLeft: -cw.value / 2 + 'px',
    marginTop: -ch.value / 2 + 'px',
    opacity: p.o,
    zIndex: p.zi,
    pointerEvents: p.o < 0.05 ? 'none' : 'auto',
    transitionDelay: a * 24 + 'ms',
    transform: `translate3d(${p.x}px, ${p.y}px, ${p.z}px) rotateX(${p.rx}deg) rotateY(${p.ry}deg) rotateZ(${p.rz}deg) scale(${p.s})`,
  }
}

/* ---------- 交互：拖动翻页、当前卡片倾斜、滚轮 ---------- */
let drag = null
let suppress = false
let lock = 0

function down(e) {
  drag = { x: e.clientX, moved: false }
}
function move(e) {
  if (drag) {
    if (Math.abs(e.clientX - drag.x) > 8) drag.moved = true
    return
  }
  const el = root.value && root.value.querySelector('.is-active .cs__tilt')
  if (!el || layoutKey.value === 'grid') return (tilt.value = null)
  const r = el.getBoundingClientRect()
  const px = (e.clientX - r.left) / r.width
  const py = (e.clientY - r.top) / r.height
  tilt.value = px < 0 || px > 1 || py < 0 || py > 1 ? null : { rx: (0.5 - py) * 10, ry: (px - 0.5) * 14, mx: px * 100, my: py * 100 }
}
function up(e) {
  if (!drag) return
  const dx = e.clientX - drag.x
  if (drag.moved) {
    suppress = true
    setTimeout(() => (suppress = false), 0)
    if (Math.abs(dx) >= 50 && layoutKey.value !== 'grid') go(dx < 0 ? 1 : -1)
  }
  drag = null
}
function wheel(e) {
  const d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY
  const t = performance.now()
  if (Math.abs(d) < 20 || layoutKey.value === 'grid' || t - lock < 420) return
  lock = t
  go(d > 0 ? 1 : -1)
}

const tiltStyle = computed(() =>
  tilt.value
    ? { transform: `rotateX(${tilt.value.rx}deg) rotateY(${tilt.value.ry}deg)`, '--mx': tilt.value.mx + '%', '--my': tilt.value.my + '%' }
    : null,
)

/* ---------- 尺寸监听 ---------- */
let ro = null
onMounted(() => {
  ro = new ResizeObserver(([en]) => {
    size.value = { w: en.contentRect.width, h: en.contentRect.height }
  })
  ro.observe(stage.value)
})
onBeforeUnmount(() => ro && ro.disconnect())
</script>

<style>
/* 让背景色可以平滑过渡到下一张卡片的主色 */
@property --tone {
  syntax: '<color>';
  inherits: true;
  initial-value: #8a84e8;
}
</style>

<style scoped>
.cs {
  --bg: #f5f5f3;          /* 暖灰白 */
  --ink: #202020;
  --muted: #7a7a7a;
  --line: color-mix(in srgb, var(--ink) 16%, transparent);
  position: relative;
  display: flex;
  flex-direction: column;
  width: 100%;
  height: 100%;
  min-height: 460px;
  overflow: hidden;
  color: var(--ink);
  font-family: 'PingFang SC', 'Noto Sans SC', 'Microsoft YaHei', system-ui, sans-serif;
  background: var(--bg);
  outline: none;
}

/* 舞台 */
.cs__stage {
  position: relative;
  flex: 1;
  min-height: 0;
  perspective: 1500px;
  touch-action: pan-y;
  user-select: none;
  cursor: grab;
}
.cs__slot {
  position: absolute;
  left: 50%;
  top: 50%;
  perspective: 800px;
  cursor: pointer;
  transition:
    transform 0.9s cubic-bezier(0.2, 0.9, 0.25, 1),
    opacity 0.6s ease;
  will-change: transform, opacity;
}
.cs__tilt {
  position: relative;
  width: 100%;
  height: 100%;
  border-radius: 8px;
  overflow: hidden;
  background: color-mix(in srgb, var(--ink) 12%, var(--bg));
  box-shadow: 0 18px 36px -22px rgba(0, 0, 0, 0.45);
  transition:
    transform 0.25s ease-out,
    box-shadow 0.6s ease;
}
.is-active .cs__tilt {
   box-shadow:
    0 32px 60px -28px rgba(0, 0, 0, 0.28),
    0 8px 20px -12px rgba(0, 0, 0, 0.18);
}
.cs__img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  pointer-events: none;
}
.cs__sheen {
  position: absolute;
  inset: 0;
  opacity: 0;
  pointer-events: none;
  background: radial-gradient(circle at var(--mx, 50%) var(--my, 50%), rgba(255, 255, 255, 0.38), transparent 55%);
  transition: opacity 0.3s ease;
}
.cs:not(.cs--grid) .is-active:hover .cs__sheen {
  opacity: 1;
}
.cs__slot:focus-visible {
  outline: none;
}

/* 网格里才显示卡片标题，并按缩小比例反向放大 */
.cs__label {
  position: absolute;
  left: calc(10px * var(--inv));
  bottom: calc(10px * var(--inv));
  padding: calc(3px * var(--inv)) calc(9px * var(--inv));
  border-radius: 999px;
  font-size: calc(12.5px * var(--inv));
  color: #1c1a2e;
  background: rgba(255, 255, 255, 0.86);
  opacity: 0;
  transition: opacity 0.5s ease;
}
.cs--grid .cs__label {
  opacity: 1;
}

/* 底部：标题 + 控件 */
.cs__dock {
  position: absolute;
  top: 28px;
  right: clamp(20px, 4vw, 56px);
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  text-align: right;
  pointer-events: none;
  z-index: 2;
}
.cs__cap h2 {
  margin: 0;
  font: 400 clamp(26px, 3.4vw, 40px) / 1.15 'Songti SC', 'Noto Serif SC', 'STSong', serif;
  letter-spacing: 0.02em;
}
.cs__cap p {
  margin: 6px 0 0;
  font-size: 14px;
  color: var(--muted);
}
.cap-enter-active,
.cap-leave-active {
  transition:
    opacity 0.28s ease,
    transform 0.28s ease;
}
.cap-enter-from {
  opacity: 0;
  transform: translateY(8px);
}
.cap-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}

@media (prefers-reduced-motion: reduce) {
  .cs__slot,
  .cs__tilt,
  .cs {
    transition-duration: 0.01ms !important;
    transition-delay: 0s !important;
  }
}
</style>