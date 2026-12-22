<script setup lang="ts">
import { ref } from 'vue';
import { Image, MapPin } from 'lucide-vue-next';
import TimelineModel from './TimelineModel.vue';

interface Stage {
  id: string;
  title: string;
  model?: { file: string; label: string; yaw?: number };
  facts: { label: string; value: string; detail?: string }[];
}

const stages: Stage[] = [
  {
    id: 'highschool',
    title: 'Cấp 3',
    model: { file: 'ha-huy-tap-gate.glb', label: 'Cổng trường THPT Hà Huy Tập' },
    facts: [
      { label: 'Trường', value: 'THPT Hà Huy Tập', detail: 'Cẩm Xuyên, Hà Tĩnh' },
      { label: 'Thời gian', value: '2019 - 2022' },
      { label: 'Hoạt động', value: 'Đội tuyển Tin học' },
      { label: 'Ngôn ngữ', value: 'C/C++, Pascal' },
    ],
  },
  {
    id: 'university',
    title: 'Đại học',
    model: { file: 'haui-a1.glb', label: 'Tòa A1 - Đại học Công nghiệp Hà Nội' },
    facts: [
      { label: 'Trường', value: 'Đại học Công nghiệp Hà Nội' },
      { label: 'Thời gian', value: '2022 - Nay' },
      { label: 'Câu lạc bộ', value: 'HIT' },
      { label: 'Thành tích', value: 'Giải Khuyến khích', detail: 'Cuộc thi Nghiên cứu khoa học' },
    ],
  },
  {
    id: 'internship',
    title: 'Thực tập',
    // Turned the other way to show the dark stair slab on its left side.
    model: { file: 'technosoft.glb', label: 'Tòa nhà Technosoft, Duy Tân, Hà Nội', yaw: 0.4 },
    facts: [
      { label: 'Nơi thực tập', value: 'Tòa nhà Technosoft', detail: 'Duy Tân, Cầu Giấy, Hà Nội' },
    ],
  },
];

// Drop photos into src/assets/memories/<stage id>/ and they show up here, sorted by file name.
const files = import.meta.glob<string>('../assets/memories/*/*.{jpg,jpeg,png,webp,avif,JPG,JPEG,PNG}', { eager: true, query: '?url', import: 'default' });
const photosOf = (id: string) => Object.keys(files).filter(path => path.includes(`/memories/${id}/`)).sort().slice(0, 4).map(path => files[path]!);
const memories: Record<string, (string | null)[]> = Object.fromEntries(stages.map(({ id }) => {
  const photos = photosOf(id);
  return [id, photos.length ? photos : [null, null, null]];
}));

const active = ref<string | null>(null);
const hover = (event: PointerEvent, id: string | null) => {
  if (event.pointerType === 'mouse') active.value = id;
};
// Mouse users already opened it by hovering; touch and keyboard toggle.
const toggle = (event: MouseEvent, id: string) => {
  if ((event as PointerEvent).pointerType === 'mouse') return;
  active.value = active.value === id ? null : id;
};

// x / y in %, size in px
const lanterns = [[5, 16, 34], [17, 9, 22], [36, 13, 18], [66, 10, 20], [84, 8, 26], [95, 20, 38]] as const;
</script>

<template>
  <section id="timeline" class="journey" aria-labelledby="journey-title" @keydown.esc="active = null">
    <h2 id="journey-title" class="sr-only">Hành trình</h2>
    <div class="journey-page">
      <div class="journey-stars" aria-hidden="true" />
      <svg class="journey-hills" viewBox="0 0 1600 420" preserveAspectRatio="none" aria-hidden="true">
        <defs><linearGradient id="journey-ground" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#141b44" /><stop offset="1" stop-color="#0b0b0d" /></linearGradient></defs>
        <path fill="#27346f" d="M0 60C160 10 300 10 460 40S760 90 940 50 1330 0 1600 50V420H0Z" />
        <path fill="url(#journey-ground)" d="M0 120c180-50 340-40 520-14s380 20 560-10 360-34 520 14V420H0Z" />
      </svg>
      <i
        v-for="([x, y, size], index) in lanterns"
        :key="index"
        class="journey-lantern"
        aria-hidden="true"
        :style="{ left: `${x}%`, top: `${y}%`, width: `${size}px`, animationDelay: `${-index * 2.3}s` }"
      />

      <div class="journey-stages">
        <article
          v-for="stage in stages"
          :key="stage.id"
          class="journey-stage"
          :class="{ 'is-active': active === stage.id, 'is-dimmed': active && active !== stage.id }"
          :aria-labelledby="`journey-${stage.id}`"
          @pointerenter="hover($event, stage.id)"
          @pointerleave="hover($event, null)"
        >
          <div class="journey-view">
            <div class="journey-model">
              <TimelineModel v-if="stage.model" :file="stage.model.file" :label="stage.model.label" :yaw="stage.model.yaw" />
              <span v-else class="journey-pin" aria-hidden="true"><MapPin /></span>
            </div>
            <ul :id="`memories-${stage.id}`" class="journey-photos" :aria-label="`Ảnh kỷ niệm: ${stage.title}`">
              <li v-for="(photo, index) in memories[stage.id]" :key="index">
                <img v-if="photo" :src="photo" :alt="`Kỷ niệm ${stage.title}, ảnh ${index + 1}`" loading="lazy" decoding="async" />
                <span v-else class="journey-photo-empty"><Image aria-hidden="true" />Ảnh sắp có</span>
              </li>
            </ul>
            <button
              type="button"
              class="journey-toggle"
              :aria-expanded="active === stage.id"
              :aria-controls="`memories-${stage.id}`"
              :aria-label="`Xem ảnh kỷ niệm: ${stage.title}`"
              @click="toggle($event, stage.id)"
            />
          </div>

          <h3 :id="`journey-${stage.id}`" class="journey-title">{{ stage.title }}</h3>
          <dl class="journey-facts">
            <div v-for="fact in stage.facts" :key="fact.label" class="journey-fact">
              <dt>{{ fact.label }}</dt>
              <dd>{{ fact.value }}<small v-if="fact.detail">{{ fact.detail }}</small></dd>
            </div>
          </dl>
        </article>
      </div>
    </div>
  </section>
</template>

<style scoped>
/* Same night scene as AboutDeki. The top is transparent because this section rises over the fading intro. */
.journey { position: relative; padding-top: 12svh; scroll-margin-top: calc(-12svh - 90px); overflow: hidden; color: var(--color-portfolio-ink); background: linear-gradient(transparent, #0b1030 30svh, #1b2560 70svh); }
.journey-page { position: relative; height: 100svh; min-height: 620px; }
.journey-stars { position: absolute; inset: 0 0 40%; opacity: .6; background-image: radial-gradient(1.5px 1.5px at 22px 34px, #fff, transparent), radial-gradient(1px 1px at 128px 92px, #ffe6b8, transparent), radial-gradient(1.5px 1.5px at 206px 160px, #cfd8ff, transparent); background-size: 250px 220px; }
.journey-hills { position: absolute; left: 0; bottom: -1px; width: 100%; height: 50%; }
.journey-lantern { position: absolute; aspect-ratio: 4 / 5; border-radius: 46% 46% 30% 30% / 40% 40% 18% 18%; background: radial-gradient(ellipse at 50% 88%, #fff0b8, #ffab45 45%, #d9481f); box-shadow: 0 0 26px 6px #ff9a3c66; }

.journey-stages { position: absolute; inset: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: clamp(20px, 3vw, 56px); padding: 11svh clamp(24px, 5vw, 90px) 0; }
.journey-stage { min-width: 0; height: 100%; }
.journey-view { position: relative; height: min(53svh, 89svh - 290px); min-height: 250px; }
.journey-model { position: absolute; inset: 0; display: grid; place-items: center; }
.journey-pin { display: grid; place-items: center; width: 132px; height: 132px; border: 1px dashed #ffc87099; border-radius: 50%; background: #0b103099; color: #ffc870; }
.journey-pin svg { width: 48px; height: 48px; stroke-width: 1.25; }
.journey-toggle { position: absolute; inset: 0; z-index: 3; border-radius: 16px; cursor: pointer; }
.journey-title { font-size: clamp(24px, 2.4vw, 36px); font-weight: 600; letter-spacing: -.035em; }
.journey-facts { display: grid; grid-template-columns: 1fr 1fr; gap: 16px 24px; margin-top: 14px; padding-top: 16px; border-top: 1px solid #ffc87066; }
.journey-fact dt { color: #ffc870; font: 10px var(--font-mono); text-transform: uppercase; letter-spacing: .12em; }
.journey-fact dd { margin-top: 6px; font-size: clamp(15px, 1.2vw, 19px); line-height: 1.4; font-weight: 500; letter-spacing: -.02em; }
.journey-fact small { display: block; font-size: 13px; font-weight: 400; letter-spacing: 0; color: var(--color-portfolio-muted); }

.journey-photos { position: absolute; inset: 0; z-index: 2; pointer-events: none; }
.journey-photos li { position: absolute; width: clamp(120px, 46%, 210px); padding: 7px 7px 24px; background: #fffaf0; border-radius: 3px; box-shadow: 0 14px 34px #0009; visibility: hidden; opacity: 0; transform: translate(var(--from-x), var(--from-y)) scale(.4); }
.journey-photos li:nth-child(1) { top: 2%; left: 0; --from-x: 50%; --from-y: 60%; --tilt: -8deg; }
.journey-photos li:nth-child(2) { top: 7%; right: 0; --from-x: -50%; --from-y: 50%; --tilt: 6deg; }
.journey-photos li:nth-child(3) { bottom: 2%; left: 6%; --from-x: 40%; --from-y: -50%; --tilt: 5deg; }
.journey-photos li:nth-child(4) { bottom: 5%; right: 3%; --from-x: -40%; --from-y: -50%; --tilt: -5deg; }
.is-active .journey-photos li { visibility: visible; opacity: 1; transform: rotate(var(--tilt)); }
.journey-photos img, .journey-photo-empty { display: block; width: 100%; aspect-ratio: 4 / 3; object-fit: cover; }
.journey-photo-empty { display: grid; place-content: center; justify-items: center; gap: 6px; background: #e9dfca; color: #4c4433; font-size: 12px; }

@media (prefers-reduced-motion: no-preference) {
  .journey-stage { transition: opacity .3s ease; }
  .journey-photos li { transition: opacity .25s ease, transform .5s cubic-bezier(.2, 1.3, .4, 1), visibility .25s; }
  .is-active .journey-photos li:nth-child(2) { transition-delay: .06s; }
  .is-active .journey-photos li:nth-child(3) { transition-delay: .12s; }
  .is-active .journey-photos li:nth-child(4) { transition-delay: .18s; }
  .journey-lantern { animation: journey-drift 10s ease-in-out infinite alternate; }
  @keyframes journey-drift { from { transform: translate(-6px, 14px) rotate(-3deg); } to { transform: translate(8px, -18px) rotate(3deg); } }
}
.is-dimmed { opacity: .35; }

/* Still one screen on phones: swipe sideways between stages. */
@media (max-width: 800px) {
  .journey-lantern { scale: .7; }
  .journey-stages { display: flex; gap: 20px; padding-inline: 24px; overflow-x: auto; overflow-y: hidden; scroll-snap-type: x mandatory; scroll-padding-inline: 24px; scrollbar-width: none; }
  .journey-stages::-webkit-scrollbar { display: none; }
  .journey-stage { flex: 0 0 84%; scroll-snap-align: start; }
  .journey-view { height: 46svh; min-height: 270px; }
}
</style>
