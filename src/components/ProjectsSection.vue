<script setup lang="ts">
import { computed, ref } from 'vue';
import { useI18n } from 'vue-i18n';
import { FolderGit2, ArrowRight, ExternalLink, Coffee } from 'lucide-vue-next';
import ProjectModal from './ProjectModal.vue';
import { sound } from '../utils/sound';
import SlantedBanner from './SlantedBanner.vue';

const selectedId = ref<string | null>(null);
const { t, tm } = useI18n();

// The words live in src/locales, under the same id.
const projects = [
  {
    id: 'dekipdf',
    year: '2026',
    tags: ['React', 'TypeScript', 'FastAPI', 'MySQL', 'Gemini / OpenAI', 'OneSignal', 'Docker'],
    demoUrl: 'https://deki-pdf.vercel.app',
    githubUrl: 'https://github.com/ADat1304/DekiPdf',
    featuredImg: `#242529 url(${import.meta.env.BASE_URL}images/dekipdf.webp) top / 100% no-repeat`
  },
  {
    id: 'intern-calendar',
    year: '2026',
    tags: ['React', 'Node.js', 'SQL Server', 'Redis / BullMQ', 'Capacitor', 'OneSignal', 'Gemini', 'Docker', 'AWS S3', 'Jenkins'],
    githubUrl: 'https://github.com/tunak7up/Calendar',
    featuredImg: `#f4f6fa url(${import.meta.env.BASE_URL}images/intern-calendar.webp) top / cover no-repeat`
  },
  {
    id: 'cafe-manager',
    year: '2025 – 2026',
    tags: ['Java', 'Quarkus', 'React', 'MySQL', 'JWT', 'Microservices'],
    githubUrl: 'https://github.com/ADat1304/Project_cafe',
    featuredImg: 'linear-gradient(135deg, #0d2a22 40%, #10b981 130%)',
    icon: Coffee
  }
];

const items = computed(() => projects.map(project => {
  const key = `projects.items.${project.id}`;
  return {
    ...project,
    title: t(`${key}.title`),
    category: t(`${key}.category`),
    role: t(`${key}.role`),
    summary: t(`${key}.summary`),
    results: tm(`${key}.results`) as string[],
  };
}));
const selectedProject = computed(() => items.value.find(item => item.id === selectedId.value) ?? null);

// x / y in %, size in px
const lanterns = [[56, 34, 22], [68, 62, 30], [80, 22, 18], [93, 48, 36]] as const;

const openProject = (id: string) => {
  sound.playPop();
  selectedId.value = id;
};

const stepProject = (offset: 1 | -1) => {
  const index = projects.findIndex(project => project.id === selectedId.value) + offset;
  openProject(projects[(index + projects.length) % projects.length]!.id);
};
</script>

<template>
  <section id="projects" class="projects-night relative pt-20 md:pt-28 pb-48 overflow-hidden">
    <div class="night-stars" aria-hidden="true" />
    <svg class="projects-hills" viewBox="0 0 1600 420" preserveAspectRatio="none" aria-hidden="true">
      <defs><linearGradient id="projects-ground" x1="0" y1="0" x2="0" y2="1"><stop stop-color="var(--hill-near)" /><stop offset="1" stop-color="var(--color-portfolio-base)" /></linearGradient></defs>
      <path fill="var(--hill-far)" d="M0 50C270 0 480 10 660 50S1140 90 1300 40 1500 10 1600 60V420H0Z" />
      <path fill="url(#projects-ground)" d="M0 150c160-34 340-60 520-14s380 20 560-10 360-34 520 14V420H0Z" />
    </svg>
    <div class="night-lanterns" aria-hidden="true">
      <i class="lantern" v-for="([x, y, size], index) in lanterns" :key="index" :style="{ left: `${x}%`, top: `${y}%`, width: `${size}px`, animationDelay: `${-index * 2.3}s` }" />
    </div>

    <div class="relative max-w-[1560px] mx-auto px-4 sm:px-6 lg:px-8">
      
      <!-- Section Header -->
      <div class="flex flex-col sm:flex-row sm:items-end justify-between gap-6 mb-16 pb-6 border-b border-portfolio-contrast/5">
        <div class="space-y-3 max-w-2xl text-left">
          <div class="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-portfolio-glow/10 border border-portfolio-glow/20 text-portfolio-accent text-xs font-mono">
            <FolderGit2 class="w-3.5 h-3.5" />
            <span>{{ $t('projects.badge') }}</span>
          </div>

          <i18n-t keypath="projects.title" tag="h2" scope="global" class="text-3xl sm:text-4xl md:text-5xl font-black text-portfolio-contrast tracking-tight">
            <template #accent><span class="text-portfolio-accent">{{ $t('projects.accent') }}</span></template>
          </i18n-t>

          <p class="text-portfolio-muted text-sm sm:text-base leading-relaxed">
            {{ $t('projects.intro') }}
          </p>
        </div>

        <SlantedBanner copy="Selected Works" class="self-start sm:self-auto" />
      </div>

      <!-- A trail of scenes of different sizes, joined by a string of lanterns -->
      <template v-for="(item, index) in items" :key="item.id">
        <div v-if="index" class="trail" :class="{ 'trail-back': index % 2 === 0 }" aria-hidden="true">
          <svg viewBox="0 0 1000 160" preserveAspectRatio="none"><path d="M200 0C200 130 740 30 740 160" vector-effect="non-scaling-stroke" /></svg>
          <i class="lantern" />
        </div>

        <article class="scene" :class="`scene-${item.id}`">
          <div class="scene-art" :style="{ background: item.featuredImg }" aria-hidden="true">
            <component :is="item.icon" v-if="item.icon" :stroke-width="1" />
          </div>

          <div class="scene-text">
            <p class="scene-meta"><span>0{{ index + 1 }}</span>{{ item.category }} · {{ item.year }}</p>
            <h3>{{ item.title.split(' — ')[0] }}<small>{{ item.title.split(' — ')[1] }}</small></h3>
            <p class="scene-summary">{{ item.summary }}</p>
            <div class="scene-actions">
              <!-- Its ::after covers the scene, so a click anywhere opens the details. -->
              <button type="button" class="scene-open" :aria-label="$t('projects.openLabel', { title: item.title })" @click="openProject(item.id)">
                {{ $t('projects.open') }}<ArrowRight class="w-4 h-4" aria-hidden="true" />
              </button>
              <a v-if="item.demoUrl" :href="item.demoUrl" target="_blank" class="scene-demo">{{ $t('projects.tryIt') }}<ExternalLink class="w-4 h-4" aria-hidden="true" /></a>
            </div>
          </div>
        </article>
      </template>
    </div>

    <!-- Case study detail modal -->
    <ProjectModal
      :project="selectedProject"
      @step="stepProject"
      @close="selectedId = null"
    />
  </section>
</template>

<style scoped>
/* Continues the night scene of TimelineSection; ends on the contact section's colour. */
.projects-night { background: linear-gradient(var(--color-portfolio-base), var(--sky) 320px, var(--sky-low) calc(100% - 160px)); }
.projects-hills { position: absolute; left: 0; bottom: -1px; width: 100%; height: 200px; }

.scene { position: relative; display: grid; align-items: center; }
.scene-art { border-radius: 20px; box-shadow: 0 30px 80px #0009, 0 0 0 1px #8e9be033; rotate: var(--tilt, 0deg); filter: brightness(.82); }
.scene:is(:hover, :focus-within) .scene-art { rotate: 0deg; scale: 1.015; filter: none; }
:root[data-theme='light'] .scene-art { box-shadow: 0 24px 60px #1c255040; filter: none; }
:root[data-theme='light'] .scene h3 { text-shadow: none; }
/* z-index without position: .scene-open::after must size to the whole scene. */
.scene-text { z-index: 1; }
.scene-meta { display: flex; gap: 12px; color: var(--color-portfolio-muted); font: 12px var(--font-mono); }
.scene-meta span { color: var(--gold); }
.scene h3 { margin-top: 14px; color: var(--color-portfolio-contrast); font-size: clamp(42px, 6vw, 92px); line-height: 1; font-weight: 800; letter-spacing: -.045em; text-shadow: 0 4px 30px var(--sky); }
.scene h3 small { display: block; margin-top: 16px; color: var(--gold); font-size: clamp(17px, 1.5vw, 23px); line-height: 1.35; font-weight: 500; letter-spacing: -.02em; }
.scene-summary { max-width: 440px; margin-top: 16px; color: var(--color-portfolio-muted); font-size: 16px; line-height: 1.65; }
.scene-actions { display: flex; flex-wrap: wrap; gap: 12px 24px; margin-top: 26px; font-size: 14px; font-weight: 600; }
.scene-open, .scene-demo { display: flex; align-items: center; gap: 8px; padding: 11px 0; }
.scene-open { color: var(--color-portfolio-contrast); border-bottom: 1px solid var(--gold); cursor: pointer; }
.scene-open::after { content: ''; position: absolute; inset: 0; }
.scene:hover .scene-open { color: var(--gold); }
.scene-demo { position: relative; z-index: 1; color: var(--color-portfolio-muted); }
.scene-demo:hover { color: var(--gold); }

.trail { position: relative; height: 170px; }
.trail-back { transform: scaleX(-1); }
.trail svg { width: 100%; height: 100%; fill: none; stroke: color-mix(in srgb, var(--gold) 50%, transparent); stroke-width: 1.5; overflow: visible; }
.trail .lantern { left: calc(47% - 17px); top: 50%; width: 34px; }

@media (min-width: 840px) {
  .scene-dekipdf { grid-template-columns: 40% 1fr; padding-left: 3%; }
  .scene-dekipdf .scene-art { --tilt: -4deg; aspect-ratio: 1176 / 1100; }
  .scene-dekipdf .scene-text { margin-left: -36px; }
  .scene-dekipdf .scene-text > :not(h3) { margin-left: 100px; }
  /* Dark letters would vanish where they overlap the dark screenshot. */
  :root[data-theme='light'] .scene-dekipdf .scene-text { margin-left: 40px; }
  :root[data-theme='light'] .scene-dekipdf .scene-text > :not(h3) { margin-left: 24px; }

  /* Runs off the right edge of the page. */
  .scene-intern-calendar { grid-template-columns: 33% 1fr; margin-right: calc(50% - 50vw); }
  .scene-intern-calendar .scene-art { order: 2; aspect-ratio: 1440 / 701; margin-right: -4%; border-radius: 20px 0 0 20px; }

  .scene-cafe-manager { grid-template-columns: auto 1fr; gap: 6%; padding-left: 11%; }
}
.scene-cafe-manager .scene-art { display: grid; place-items: center; width: clamp(200px, 25vw, 380px); aspect-ratio: 1; border-radius: 50%; color: #ffffffb3; box-shadow: 0 0 110px #10b98155; }
.scene-cafe-manager .scene-art svg { width: 42%; height: 42%; }

@media (max-width: 839px) {
  .scene { gap: 28px; }
  .scene-dekipdf .scene-art { --tilt: -3deg; width: 82%; aspect-ratio: 1; }
  .scene-intern-calendar .scene-art { aspect-ratio: 1440 / 900; margin-right: calc(50% - 50vw); border-radius: 16px 0 0 16px; }
  .scene-cafe-manager .scene-art { justify-self: center; }
  .trail { height: 110px; }
}
@media (prefers-reduced-motion: no-preference) {
  .scene-art { transition: rotate .5s cubic-bezier(.2, 1.3, .4, 1), scale .5s ease, filter .3s ease; }
}
</style>
