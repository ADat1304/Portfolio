<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import HeroSection from './HeroSection.vue';
import AboutDeki from './AboutDeki.vue';
import { introScroll, introTransition, smooth } from '../three/scroll-story';

gsap.registerPlugin(ScrollTrigger);
const root = ref<HTMLElement>();
const revealProgress = ref(1);
let media: gsap.MatchMedia | undefined;

onMounted(() => {
  media = gsap.matchMedia();
  media.add('(prefers-reduced-motion: no-preference)', () => {
    const element = root.value!;
    introScroll.active = true;
    const timeline = gsap.timeline({
      defaults: { ease: 'none' },
      onUpdate: () => {
        const { progress } = introScroll;
        revealProgress.value = introTransition(progress).reveal;
        element.dataset.scrollProgress = String(progress);
      },
      scrollTrigger: {
        trigger: element,
        start: 'top top',
        end: 'bottom bottom',
        scrub: true,
        invalidateOnRefresh: true,
      },
    });
    timeline.to(introScroll, { progress: 1, duration: 1 }, 0);
    timeline.to('.intro-sticky-frame', { '--to-sky': 1, duration: 0.24 }, 0.06);
    timeline.fromTo('.story-about', { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.1 }, 0.22);
    timeline.fromTo('.about-moon', { yPercent: 45 }, { yPercent: 0, duration: 0.3 }, 0.2);
    timeline.fromTo('.about-hills', { yPercent: 25 }, { yPercent: 0, duration: 0.24 }, 0.2);
    timeline.fromTo('.about-lanterns, .about-orbit', { opacity: 0 }, { opacity: 1, duration: 0.25 }, 0.46);
    // Same window and curve as introTransition().exit, which fades the model.
    timeline.to('.story-about, .intro-progress', { autoAlpha: 0, duration: 0.12, ease: smooth }, 0.85);
    timeline.to('.intro-sticky-frame', { '--to-base': 1, duration: 0.12, ease: smooth }, 0.85);
    timeline.to('.intro-progress-fill', { scaleX: 1, duration: 1 }, 0);
    return () => {
      introScroll.active = false;
      introScroll.progress = 0;
      revealProgress.value = 1;
      delete element.dataset.scrollProgress;
    };
  }, root.value);
});

onUnmounted(() => media?.revert());
</script>

<template>
  <div id="hero" ref="root" class="scroll-intro">
    <div class="intro-sticky-frame">
      <HeroSection class="intro-workspace" />
      <AboutDeki class="story-about" :reveal-progress="revealProgress" />
      <div class="intro-progress" aria-hidden="true"><div class="intro-progress-fill" /></div>
    </div>
    <div id="about" class="intro-about-anchor" aria-hidden="true" />
  </div>
</template>

<style>
/* The next section rises over the pinned scene while it fades. */
.scroll-intro { position: relative; height: 480svh; margin-bottom: -40svh; }
/* lvh: no strip of the page shows below the scene when a phone hides its address bar. */
.intro-sticky-frame { position: sticky; top: 0; height: 100lvh; overflow: hidden; --to-sky: 0; --to-base: 0; background: color-mix(in srgb, color-mix(in srgb, var(--room), var(--sky) calc(var(--to-sky) * 100%)), var(--color-portfolio-base) calc(var(--to-base) * 100%)); }
.intro-sticky-frame .intro-workspace { position: absolute; inset: 0; height: 100%; }
.intro-sticky-frame .story-about { position: absolute; inset: 0; width: auto; visibility: hidden; }
.intro-progress { position: absolute; bottom: 0; left: 0; right: 0; height: 2px; background: #ffffff14; }
.intro-progress-fill { height: 100%; background: var(--color-portfolio-glow); transform: scaleX(0); transform-origin: left; }
.intro-about-anchor { position: absolute; top: 160svh; width: 1px; height: 1px; pointer-events: none; }
@media (max-width: 800px) {
  .scroll-intro { height: 540svh; }
  .intro-about-anchor { top: 180svh; }
}
@media (prefers-reduced-motion: reduce) {
  .scroll-intro { height: auto; margin-bottom: 0; }
  .intro-sticky-frame { position: relative; height: auto; overflow: visible; background: var(--color-portfolio-base); }
  .intro-sticky-frame .intro-workspace { position: relative; height: 100svh; background: var(--room); }
  .intro-sticky-frame .story-about { position: relative; inset: auto; width: auto; height: 100svh; visibility: visible; }
  .intro-about-anchor { top: 100svh; }
  .intro-progress { display: none; }
}
</style>
