<script setup lang="ts">
import { ref, watch, type Component } from 'vue';
import { X, ExternalLink, Github, CheckCircle, ArrowLeft, ArrowRight } from 'lucide-vue-next';
import { sound } from '../utils/sound';

export interface ProjectDetail {
  id: string;
  title: string;
  category: string;
  role: string;
  year: string;
  summary: string;
  results: string[];
  tags: string[];
  demoUrl?: string;
  githubUrl?: string;
  featuredImg: string;
  icon?: Component;
}

defineProps<{ project: ProjectDetail | null }>();

const emit = defineEmits<{
  (e: 'close'): void;
  (e: 'step', offset: 1 | -1): void;
}>();

const dialog = ref<HTMLDialogElement>();
watch(dialog, element => element?.showModal());

// Esc, the X and the backdrop all end in the dialog's own close event.
const onClose = () => {
  sound.playClick(400);
  emit('close');
};
</script>

<template>
  <Teleport to="body">
    <dialog
      v-if="project"
      ref="dialog"
      aria-labelledby="project-modal-title"
      data-lenis-prevent
      class="fixed inset-0 w-full h-full max-w-none max-h-none text-portfolio-ink flex items-center justify-center p-4 sm:p-6 md:p-10 bg-[#070a1f]/80 backdrop-blur-md"
      @click.self="dialog?.close()"
      @close="onClose"
    >
      <div class="relative flex flex-col w-full max-w-5xl max-h-full overflow-hidden rounded-3xl bg-(--panel) border border-[#8e9be0]/20 shadow-2xl">
        <button
          type="button"
          :aria-label="$t('projects.close')"
          class="absolute top-4 right-4 z-10 w-10 h-10 rounded-full bg-[#0b1030]/80 hover:bg-[#1b2560] text-white flex items-center justify-center border border-white/15 transition-colors cursor-pointer"
          @click="dialog?.close()"
        >
          <X class="w-5 h-5" aria-hidden="true" />
        </button>

        <!-- Keyed so another project starts at the top. -->
        <div :key="project.id" class="project-body min-h-0 flex-1 overflow-y-auto overscroll-contain md:grid md:grid-cols-[5fr_6fr]">
          <div class="relative flex flex-col justify-end min-h-60 md:min-h-[480px] p-6 sm:p-8" :style="{ background: project.featuredImg }">
            <div class="absolute inset-0 bg-linear-to-t from-[#0b1030]/90 to-transparent to-60%" />
            <component :is="project.icon" v-if="project.icon" class="absolute left-1/2 top-[42%] w-24 h-24 md:w-40 md:h-40 -translate-1/2 text-white/30" :stroke-width="1" aria-hidden="true" />
            <div class="relative flex flex-wrap gap-3">
              <a
                v-if="project.demoUrl"
                :href="project.demoUrl"
                target="_blank"
                class="flex items-center gap-2 px-5 py-2.5 rounded-full bg-portfolio-action text-white font-semibold text-sm hover:opacity-90 transition-opacity"
              >
                {{ $t('projects.demo') }}<ExternalLink class="w-4 h-4" aria-hidden="true" />
              </a>
              <a
                v-if="project.githubUrl"
                :href="project.githubUrl"
                target="_blank"
                class="flex items-center gap-2 px-5 py-2.5 rounded-full bg-[#0b1030]/80 hover:bg-[#1b2560] text-white font-semibold text-sm border border-white/20 transition-colors"
              >
                <Github class="w-4 h-4" aria-hidden="true" />GitHub
              </a>
            </div>
          </div>

          <div class="p-6 sm:p-8 md:p-10">
            <p class="text-xs text-portfolio-muted font-mono md:pr-10">{{ project.category }} &bull; {{ project.year }}</p>
            <h3 id="project-modal-title" class="mt-3 text-2xl sm:text-3xl font-extrabold text-portfolio-contrast tracking-tight text-balance">{{ project.title }}</h3>
            <dl class="project-facts">
              <div>
                <dt>{{ $t('projects.summary') }}</dt>
                <dd>{{ project.summary }}</dd>
              </div>
              <div>
                <dt>{{ $t('projects.role') }}</dt>
                <dd>{{ project.role }}</dd>
              </div>
              <div>
                <dt>{{ $t('projects.results') }}</dt>
                <dd>
                  <ul class="space-y-2.5">
                    <li v-for="res in project.results" :key="res" class="flex items-start gap-2.5">
                      <CheckCircle class="w-4 h-4 text-(--gold) shrink-0 mt-1" aria-hidden="true" />{{ res }}
                    </li>
                  </ul>
                </dd>
              </div>
              <div>
                <dt>{{ $t('projects.tags') }}</dt>
                <dd class="flex flex-wrap gap-2">
                  <span v-for="tag in project.tags" :key="tag" class="px-2.5 py-1 rounded-md text-xs font-mono bg-portfolio-contrast/5 text-portfolio-muted border border-portfolio-contrast/10">{{ tag }}</span>
                </dd>
              </div>
            </dl>
          </div>
        </div>

        <nav class="flex justify-between border-t border-[#8e9be0]/20 px-3 sm:px-5 py-2 text-sm" :aria-label="$t('projects.steps')">
          <button type="button" class="project-step" @click="emit('step', -1)"><ArrowLeft class="w-4 h-4" aria-hidden="true" />{{ $t('projects.previous') }}</button>
          <button type="button" class="project-step" @click="emit('step', 1)">{{ $t('projects.next') }}<ArrowRight class="w-4 h-4" aria-hidden="true" /></button>
        </nav>
      </div>
    </dialog>
  </Teleport>
</template>

<style scoped>
/* Same gold labels and line as the journey and contact sections. */
.project-facts { display: grid; gap: 22px; margin-top: 20px; padding-top: 22px; border-top: 1px solid var(--gold-line); }
.project-facts dt { color: var(--gold); font: 11px var(--font-mono); text-transform: uppercase; letter-spacing: .12em; }
.project-facts dd { margin-top: 8px; font-size: 15px; line-height: 1.6; }
.project-step { display: flex; align-items: center; gap: 8px; padding: 10px 12px; border-radius: 99px; color: var(--color-portfolio-muted); font-weight: 600; cursor: pointer; }
.project-step:hover { color: var(--gold); }
.project-step:focus-visible { outline-offset: -2px; }
@media (prefers-reduced-motion: no-preference) {
  .project-body { animation: project-in .3s ease-out; }
  @keyframes project-in { from { opacity: 0; } }
}
</style>
