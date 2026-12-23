<script setup lang="ts">
defineProps<{ copy: string }>();
</script>

<template>
  <div class="slanted-banner inline-flex items-center gap-2 py-1.5 px-3.5 font-mono text-[11px] md:text-xs font-semibold tracking-wider uppercase rounded-sm border border-portfolio-glow/40 bg-portfolio-maroon/65 text-portfolio-accent backdrop-blur-md select-none">
    <span class="w-1.5 h-1.5 rounded-full animate-pulse bg-portfolio-glow" />
    <span>{{ copy }}</span>
  </div>
</template>

<style scoped>
.slanted-banner {
  transform: rotate(-5deg);
  box-shadow: 0 4px 16px -2px rgba(0, 0, 0, 0.4);
}
</style>
