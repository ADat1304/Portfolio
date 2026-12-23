<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue';
import type { Experience } from '../three/experience';
import { light } from '../theme';

const canvas = ref<HTMLCanvasElement>();
const progress = ref(0);
const ready = ref(false);
const failed = ref(false);
const message = ref('');

let experience: Experience | undefined;
let timer: ReturnType<typeof setTimeout>;
let mounted = true;

const notify = (text: string) => {
  message.value = text;
  clearTimeout(timer);
  timer = setTimeout(() => { message.value = ''; }, 3500);
};

onMounted(async () => {
  try {
    const { Experience } = await import('../three/experience');
    if (!mounted) return;
    experience = new Experience(canvas.value!, notify);
    await experience.init(value => { progress.value = Math.round(value); });
    if (!mounted) return;
    experience.setDaylight(light.value);
    ready.value = true;
  } catch (error) {
    console.error('Deki 3D initialization failed:', error);
    experience?.destroy();
    if (mounted) {
      failed.value = true;
      ready.value = true;
      document.documentElement.classList.add('three-unavailable');
    }
  }
});
watch(light, value => experience?.setDaylight(value));
onUnmounted(() => {
  mounted = false;
  clearTimeout(timer);
  experience?.destroy();
  document.documentElement.classList.remove('three-unavailable');
});
</script>
<template>
  <canvas ref="canvas" class="deki-canvas" aria-hidden="true" />
  <Transition name="preloader">
    <div v-if="!ready" class="deki-preloader">
      <!-- The round window of Deki's room: the moon, or the sun by day, rises in it as the models load. -->
      <div class="loader-window" role="progressbar" aria-label="Đang tải cảnh 3D" aria-valuemin="0" aria-valuemax="100" :aria-valuenow="progress">
        <div class="night-stars inset-0!" />
        <div class="loader-moon" :style="{ transform: `translateY(${(100 - progress) * 1.8}%)` }" />
      </div>
      <p class="loader-percent" aria-hidden="true">{{ progress }}<span>%</span></p>
      <p class="loader-text" role="status">{{ progress < 80 ? `${light ? 'Mặt trời' : 'Trăng'} đang lên, Deki đang dọn phòng đón bạn...` : light ? 'Sắp xong rồi, đang mở cửa sổ...' : 'Sắp xong rồi, đang thắp đèn lồng...' }}</p>
      <button type="button" class="loader-skip" @click="ready = true">Xem nội dung trước</button>
    </div>
  </Transition>
  <div v-if="failed" class="deki-status" role="status">Chưa mở được 3D. Bạn vẫn có thể xem nội dung; tải lại trang để thử lại.</div>
  <Transition name="preloader"><div v-if="message" class="deki-toast" role="status">{{ message }}</div></Transition>
</template>
