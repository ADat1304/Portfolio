import { nextTick, ref, watch } from 'vue';

// index.html sets the attribute before the first paint, so a returning visitor never sees the other theme flash by.
export const light = ref(document.documentElement.dataset.theme === 'light');

watch(light, value => {
  document.documentElement.dataset.theme = value ? 'light' : 'dark';
  try {
    localStorage.setItem('theme', value ? 'light' : 'dark');
  } catch {
    // Storage can be blocked; the choice then lasts for this visit only.
  }
});

export function toggleTheme() {
  const swap = () => { light.value = !light.value; return nextTick(); };
  if (!document.startViewTransition || matchMedia('(prefers-reduced-motion: reduce)').matches) void swap();
  else document.startViewTransition(swap);
}
