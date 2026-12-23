<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue';
import type { createPeachTree } from '../three/peach-tree';
import emailQr from '../assets/email-qr.svg';
import { sound } from '../utils/sound';

const canvas = ref<HTMLCanvasElement>();
const status = ref<'loading' | 'ready' | 'failed'>('loading');
const revealed = ref(false);
let observer: IntersectionObserver | undefined;
let tree: Awaited<ReturnType<typeof createPeachTree>> | undefined;
let visible = false;
let started = false;
let disposed = false;

async function start() {
  const { createPeachTree } = await import('../three/peach-tree');
  if (disposed) return;
  const created = await createPeachTree(canvas.value!, emailQr);
  if (disposed) return created.dispose();
  tree = created;
  tree.setVisible(visible);
  status.value = 'ready';
}

const toggle = () => {
  revealed.value = !revealed.value;
  sound.playPop();
  tree?.reveal(revealed.value);
};

onMounted(() => {
  // Load only when the section is near, so the hero is not slowed down.
  observer = new IntersectionObserver(entries => {
    visible = entries[entries.length - 1]!.isIntersecting;
    tree?.setVisible(visible);
    if (!visible || started) return;
    started = true;
    start().catch(error => {
      console.error('Peach tree failed:', error);
      status.value = 'failed';
    });
  }, { rootMargin: '300px' });
  observer.observe(canvas.value!);
});

onUnmounted(() => {
  disposed = true;
  observer?.disconnect();
  tree?.dispose();
});
</script>

<template>
  <!-- Without WebGL the flat code does the same job. -->
  <img v-if="status === 'failed'" :src="emailQr" alt="Mã QR mở email gửi cho Đạt" width="240" height="240" class="m-auto rounded-2xl" />
  <button
    v-else
    type="button"
    class="peach-tree"
    :disabled="status !== 'ready'"
    :aria-pressed="revealed"
    aria-label="Cây đào 3D giấu mã QR gửi email cho Đạt"
    @click="toggle"
  >
    <span class="peach-moon" aria-hidden="true" />
    <canvas ref="canvas" class="relative block w-full h-[calc(100%-48px)] transition-opacity duration-700" :class="status === 'ready' ? 'opacity-100' : 'opacity-0'" />
    <span v-show="status === 'ready'" class="peach-hint">{{ revealed ? 'Quét để gửi email · chạm để cây nở lại' : 'Chạm vào cây để hiện mã QR' }}</span>
  </button>
</template>

<style scoped>
.peach-tree { position: relative; display: block; width: 100%; height: 580px; border-radius: 24px; cursor: pointer; }
.peach-moon { position: absolute; top: 5%; left: 50%; width: min(68%, 380px); aspect-ratio: 1; translate: -50%; border-radius: 50%; background: radial-gradient(circle at 42% 38%, #fff6dd, #f8dfa8 62%, #eec27c); box-shadow: 0 0 70px 14px #f6cf8a4d, 0 0 180px 50px #f0b86626; }
.peach-hint { position: absolute; bottom: 0; left: 50%; translate: -50%; width: max-content; max-width: 100%; padding: 8px 16px; color: #ffc870; font-size: 13px; font-weight: 600; }
@media (max-width: 800px) { .peach-tree { height: 480px; } }
</style>
