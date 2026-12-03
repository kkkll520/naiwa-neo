<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

defineProps({
  // 每项：{ id, image, title, description }
  cards: { type: Array, required: true },
  columns: { type: Number, default: 6 },
})

const openedCard = ref(null)

function onKeydown(event) {
  if (event.key === 'Escape') openedCard.value = null
}
onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <div class="card-grid" :style="{ '--columns': columns }">
    <button
      v-for="card in cards"
      :key="card.id"
      type="button"
      class="card"
      :aria-label="card.title"
      @click="openedCard = card"
    >
      <img v-if="card.image" class="card-photo" :src="card.image" :alt="card.title" loading="lazy" />
    </button>
  </div>

  <div v-if="openedCard" class="backdrop" @click.self="openedCard = null">
    <section class="dialog" role="dialog" aria-modal="true" :aria-label="openedCard.title">
      <div class="dialog-photo">
        <img v-if="openedCard.image" :src="openedCard.image" :alt="openedCard.title" />
      </div>
      <div class="dialog-content">
        <h2 class="dialog-title">{{ openedCard.title }}</h2>
        <p class="dialog-description">{{ openedCard.description }}</p>
      </div>
      <button type="button" class="dialog-close" aria-label="关闭" @click="openedCard = null">×</button>
    </section>
  </div>
</template>

<style scoped>
.card-grid {
  --bg: #f5f5f3;
  display: grid;
  grid-template-columns: repeat(var(--columns), minmax(0, 1fr));
  gap: 20px;
  background: #f5f5f3;
}
.card {
  aspect-ratio: 2 / 3;
  width: 100%;
  padding: 0;
  overflow: hidden;
  border: 0;
  border-radius: 14px;
  background: var(--bg);
  cursor: pointer;
  box-shadow: 0 2px 10px rgb(0 0 0 / 0.08);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.card:hover,
.card:focus-visible {
  transform: translateY(-4px);
  box-shadow: 0 10px 24px rgb(0 0 0 / 0.14);
}
.card:focus-visible {
  outline: 3px solid #4f8cff;
  outline-offset: 2px;
}
.card-photo,
.dialog-photo img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.backdrop {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: grid;
  place-items: center;
  padding: 24px;
  background: rgb(15 18 28 / 0.6);
}
.dialog {
  position: relative;
  display: flex;
  width: min(760px, 100%);
  max-height: 100%;
  overflow: hidden;
  border-radius: 18px;
  background: #fff;
  box-shadow: 0 24px 60px rgb(0 0 0 / 0.3);
}
.dialog-photo {
  flex: 0 0 42%;
  aspect-ratio: 2 / 3;
  background: #e5e7eb;
}
.dialog-content {
  flex: 1;
  padding: 36px 32px;
  overflow-y: auto;
  text-align: left;
}
.dialog-title {
  margin: 0 0 14px;
  font-size: 24px;
  color: #1f2430;
}
.dialog-description {
  margin: 0;
  font-size: 15px;
  line-height: 1.8;
  color: #4b5563;
  white-space: pre-line;
}
.dialog-close {
  position: absolute;
  top: 12px;
  right: 12px;
  width: 34px;
  height: 34px;
  padding: 0;
  border: 0;
  border-radius: 50%;
  background: rgb(0 0 0 / 0.06);
  font-size: 22px;
  line-height: 1;
  color: #4b5563;
  cursor: pointer;
}
.dialog-close:hover {
  background: rgb(0 0 0 / 0.12);
}

@media (max-width: 1100px) {
  .card-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}
@media (max-width: 720px) {
  .card-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }
  .dialog {
    flex-direction: column;
    overflow-y: auto;
  }
  .dialog-photo {
    flex: none;
    aspect-ratio: 3 / 2;
  }
  .dialog-content {
    overflow: visible;
    padding: 24px 20px;
  }
}
</style>
