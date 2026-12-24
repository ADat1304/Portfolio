<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue';
import { Volume2, VolumeX, Menu, X, ArrowUpRight, Moon, Sun } from 'lucide-vue-next';
import { sound } from '../utils/sound';
import { light, toggleTheme } from '../theme';
import { languages } from '../i18n';

const isScrolled = ref(false);
const mobileMenuOpen = ref(false);
const soundEnabled = ref(true);
const activeSection = ref<string>('hero');

const navItems = [
  { id: 'hero', href: '#hero' },
  { id: 'about', href: '#about' },
  { id: 'timeline', href: '#timeline' },
  { id: 'projects', href: '#projects' },
  { id: 'contact', href: '#contact' },
];

const toggleSound = () => {
  soundEnabled.value = !soundEnabled.value;
  sound.enabled = soundEnabled.value;
  if (soundEnabled.value) sound.playPop();
};

const handleScroll = () => {
  isScrolled.value = window.scrollY > 40;

  // Active section detection
  const scrollPosition = window.scrollY + 200;
  for (const item of navItems) {
    const el = document.querySelector(item.href);
    if (el instanceof HTMLElement) {
      const top = el.getBoundingClientRect().top + window.scrollY;
      const height = el.offsetHeight;
      if (scrollPosition >= top && scrollPosition < top + height) {
        activeSection.value = item.id;
      }
    }
  }
  const about = document.getElementById('about');
  // The timeline overlaps the end of the intro, so its top is where the intro stops.
  const timeline = document.getElementById('timeline');
  if (timeline && about && scrollPosition < timeline.getBoundingClientRect().top + window.scrollY) {
    activeSection.value = scrollPosition >= about.getBoundingClientRect().top + window.scrollY ? 'about' : 'hero';
  }
};

const scrollToSection = (e: MouseEvent, href: string) => {
  sound.playClick();
  mobileMenuOpen.value = false;
  e.preventDefault();
  const target = document.querySelector(href);
  if (target) {
    target.scrollIntoView({
      behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth',
    });
  }
};

onMounted(() => {
  window.addEventListener('scroll', handleScroll, { passive: true });
  handleScroll();
});

onUnmounted(() => {
  window.removeEventListener('scroll', handleScroll);
});
</script>

<template>
  <header
    class="fixed top-0 left-0 right-0 z-50 transition-all duration-300 pointer-events-none"
    :class="isScrolled ? 'py-3' : 'py-5'"
  >
    <div class="max-w-[1560px] mx-auto px-4 sm:px-6 lg:px-8">
      <div class="relative flex items-center justify-end pointer-events-auto">
        <!-- Desktop Navigation with Pill Indicator -->
        <nav class="hidden md:flex absolute left-1/2 -translate-x-1/2 w-max items-center gap-1 bg-portfolio-bar/80 p-1.5 rounded-full border border-portfolio-contrast/10 backdrop-blur-xl shadow-xl shadow-black/30">
          <a
            v-for="item in navItems"
            :key="item.id"
            :href="item.href"
            @click="(e) => scrollToSection(e, item.href)"
            class="relative px-3.5 py-1.5 text-xs font-medium rounded-full transition-all duration-200 select-none"
            :class="
              activeSection === item.id
                ? 'text-[#fff1f3] bg-[#c91f38] border border-[#f04458]/30 shadow-sm'
                : 'text-portfolio-muted hover:text-portfolio-contrast hover:bg-portfolio-contrast/5 border border-transparent'
            "
          >
            <span class="relative z-10">{{ $t(`nav.${item.id}`) }}</span>
          </a>
        </nav>

        <!-- Right actions -->
        <div class="flex items-center gap-2.5">
          <!-- Audio toggle -->
          <button
            @click="toggleSound"
            :title="$t(soundEnabled ? 'nav.soundOff' : 'nav.soundOn')"
            class="w-9 h-9 rounded-full flex items-center justify-center bg-portfolio-bar/80 hover:bg-portfolio-contrast/10 text-portfolio-muted hover:text-portfolio-contrast border border-portfolio-contrast/10 backdrop-blur-md transition-all text-xs"
          >
            <Volume2 v-if="soundEnabled" class="w-4 h-4 text-[#f04458]" />
            <VolumeX v-else class="w-4 h-4 text-portfolio-subtle" />
          </button>

          <button
            type="button"
            @click="sound.playPop(); toggleTheme()"
            :title="$t(light ? 'nav.toNight' : 'nav.toDay')"
            :aria-label="$t(light ? 'nav.toNight' : 'nav.toDay')"
            class="w-9 h-9 rounded-full flex items-center justify-center bg-portfolio-bar/80 hover:bg-portfolio-contrast/10 text-portfolio-muted hover:text-portfolio-contrast border border-portfolio-contrast/10 backdrop-blur-md transition-all"
          >
            <Moon v-if="light" class="w-4 h-4" aria-hidden="true" />
            <Sun v-else class="w-4 h-4" aria-hidden="true" />
          </button>

          <!-- The native list lies invisibly over the short code, so phones open their own picker. -->
          <div class="relative w-9 h-9 rounded-full flex items-center justify-center bg-portfolio-bar/80 hover:bg-portfolio-contrast/10 text-portfolio-muted hover:text-portfolio-contrast border border-portfolio-contrast/10 backdrop-blur-md transition-all has-focus-visible:outline-2 has-focus-visible:outline-offset-4 has-focus-visible:outline-[#e8b17d]">
            <span class="text-xs font-semibold uppercase" aria-hidden="true">{{ $i18n.locale }}</span>
            <select name="language"
              v-model="$i18n.locale"
              :title="$t('nav.language')"
              :aria-label="$t('nav.language')"
              class="absolute inset-0 w-full h-full rounded-full opacity-0 cursor-pointer text-sm bg-portfolio-bar text-portfolio-ink"
            >
              <option v-for="(name, id) in languages" :key="id" :value="id" :lang="id">{{ name }}</option>
            </select>
          </div>

          <!-- Contact CTA Button -->
          <a
            href="#contact"
            @click="(e) => scrollToSection(e, '#contact')"
            class="hidden sm:max-md:inline-flex lg:inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold bg-[#c91f38] text-[#fff1f3] border border-[#f04458]/40 hover:bg-[#d12340] hover:border-[#f04458]/70 shadow-lg shadow-[#f04458]/10 transition-all hover:scale-[1.02]"
          >
            <span>{{ $t('nav.connect') }}</span>
            <ArrowUpRight class="w-3.5 h-3.5 text-[#f04458]" />
          </a>

          <!-- Mobile Hamburger -->
          <button
            @click="mobileMenuOpen = !mobileMenuOpen"
            :aria-label="$t(mobileMenuOpen ? 'nav.closeMenu' : 'nav.openMenu')"
            :aria-expanded="mobileMenuOpen"
            class="md:hidden w-9 h-9 rounded-xl flex items-center justify-center bg-portfolio-bar/80 border border-portfolio-contrast/10 text-portfolio-muted hover:text-portfolio-contrast backdrop-blur-md"
          >
            <Menu v-if="!mobileMenuOpen" class="w-5 h-5" />
            <X v-else class="w-5 h-5" />
          </button>
        </div>

      </div>

      <!-- Mobile dropdown -->
      <div
        v-if="mobileMenuOpen"
        class="md:hidden mt-3 p-4 rounded-2xl bg-portfolio-bar/95 border border-portfolio-contrast/10 backdrop-blur-2xl shadow-2xl space-y-1.5 pointer-events-auto"
      >
        <a
          v-for="item in navItems"
          :key="item.id"
          :href="item.href"
          @click="(e) => scrollToSection(e, item.href)"
          class="block px-3.5 py-2.5 text-sm rounded-xl transition-all font-medium"
          :class="
            activeSection === item.id
              ? 'text-[#fff1f3] bg-[#c91f38] border border-[#f04458]/30'
              : 'text-portfolio-muted hover:text-[#f04458] hover:bg-portfolio-contrast/5'
          "
        >
          {{ $t(`nav.${item.id}`) }}
        </a>
      </div>

    </div>
  </header>
</template>
