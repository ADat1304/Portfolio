<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue';
import { useI18n } from 'vue-i18n';
import type { createQrTree } from '../three/qr-tree';
import emailQr from '../assets/email-qr.svg';
import githubQr from '../assets/github-qr.svg';
import facebookQr from '../assets/facebook-qr.svg';
import { sound } from '../utils/sound';

const props = defineProps<{ email: string }>();
// Each picture encodes its href; regenerate it (25 modules, level M) when the address changes.
const codes = [
  { name: 'Email', href: `mailto:${props.email}`, qr: emailQr, tree: 'green' },
  { name: 'GitHub', href: 'https://github.com/ADat1304', qr: githubQr, tree: 'peach' },
  { name: 'Facebook', href: 'https://www.facebook.com/datvit2k5', qr: facebookQr, tree: 'mai' },
] as const;

const canvas = ref<HTMLCanvasElement>();
const status = ref<'loading' | 'ready' | 'failed'>('loading');
const revealed = ref(false);
const selected = ref(0);
const code = computed(() => codes[selected.value]!);
const { t } = useI18n();
const action = computed(() => t(`qr.actions.${code.value.name}`));
let observer: IntersectionObserver | undefined;
let loader: IntersectionObserver | undefined;
let tree: Awaited<ReturnType<typeof createQrTree>> | undefined;
let visible = false;
let disposed = false;

async function start() {
  const { createQrTree } = await import('../three/qr-tree');
  if (disposed) return;
  const created = await createQrTree(canvas.value!, codes);
  if (disposed) return created.dispose();
  tree = created;
  tree.setVisible(visible);
  status.value = 'ready';
}

const show = (value: boolean, index = selected.value) => {
  revealed.value = value;
  selected.value = index;
  sound.playPop();
  tree?.reveal(value, index);
};

onMounted(() => {
  observer = new IntersectionObserver(entries => {
    visible = entries[entries.length - 1]!.isIntersecting;
    tree?.setVisible(visible);
  }, { rootMargin: '100px' });
  observer.observe(canvas.value!);
  // Built while the visitor is still in the projects: on a phone, one swipe is enough to pass an unfinished tree.
  loader = new IntersectionObserver(entries => {
    if (!entries[entries.length - 1]!.isIntersecting) return;
    loader?.disconnect();
    start().catch(error => {
      console.error('QR tree failed:', error);
      status.value = 'failed';
      revealed.value = true;
    });
  }, { rootMargin: '2000px' });
  loader.observe(canvas.value!);
});

onUnmounted(() => {
  disposed = true;
  observer?.disconnect();
  loader?.disconnect();
  tree?.dispose();
});
</script>

<template>
  <div class="qr-garden">
    <!-- Without WebGL the flat code does the same job. -->
    <img v-if="status === 'failed'" :src="code.qr" :alt="$t('qr.image', { action })" width="240" height="240" class="mx-auto rounded-2xl" />
    <button
      v-else
      type="button"
      class="qr-tree"
      :disabled="status !== 'ready'"
      :aria-pressed="revealed"
      :aria-label="$t('qr.tree', { action })"
      @click="show(!revealed)"
    >
      <span class="qr-moon" aria-hidden="true" />
      <canvas ref="canvas" class="relative block w-full h-full transition-opacity duration-700" :class="status === 'ready' ? 'opacity-100' : 'opacity-0'" />
    </button>
    <div class="qr-codes" role="group" :aria-label="$t('qr.choose')">
      <button v-for="({ name }, index) in codes" :key="name" type="button" :disabled="status === 'loading'" :aria-pressed="selected === index" @click="show(false, index)">{{ name }}</button>
    </div>
    <p class="qr-hint">
      <i18n-t v-if="revealed" keypath="qr.scan" scope="global">
        <template #link><a :href="code.href" :target="code.href.startsWith('http') ? '_blank' : undefined" rel="noopener">{{ $t('qr.link') }}</a></template>
        <template #action>{{ action }}</template>
      </i18n-t>
      <template v-else>{{ $t('qr.hint', { name: code.name }) }}</template>
    </p>
  </div>
</template>

<style scoped>
.qr-tree { position: relative; display: block; width: 100%; height: 532px; border-radius: 24px; cursor: pointer; }
.qr-moon { position: absolute; top: 5%; left: 50%; width: min(68%, 380px); aspect-ratio: 1; translate: -50%; border-radius: 50%; background: var(--orb); box-shadow: 0 0 70px 14px #f6cf8a4d, 0 0 180px 50px #f0b86626; }
.qr-codes { position: relative; display: flex; justify-content: center; gap: 10px; margin-top: 16px; }
.qr-codes button { padding: 8px 18px; border: 1px solid var(--gold-line); border-radius: 99px; color: var(--gold); font-size: 14px; font-weight: 600; cursor: pointer; }
.qr-codes button:hover { background: var(--gold-soft); }
.qr-codes button[aria-pressed="true"] { background: var(--gold); color: var(--on-gold); }
.qr-hint { position: relative; margin-top: 12px; color: var(--color-portfolio-muted); font-size: 13px; text-align: center; }
.qr-hint a { color: var(--gold); text-decoration: underline; }
@media (max-width: 800px) {
  .qr-tree { height: 432px; }
  /* A screen of its own, so a swipe out of the projects stops at the tree and not at the form below it. */
  .qr-garden { display: flex; flex-direction: column; justify-content: center; min-height: calc(100svh - 80px); }
}
</style>
