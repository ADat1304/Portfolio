<template>
  <section :aria-label="$t('scene.room')" class="relative w-full h-[92vh] sm:h-[95vh] md:h-screen flex items-center justify-center overflow-hidden">
    <!-- Ambient backlight harmonizing with the wall atmosphere -->
    <div class="absolute inset-0 bg-radial from-white/5 to-transparent pointer-events-none -z-10" />

    <!-- Fullscreen 3D Viewport Target -->
    <div
      data-scene="workspace"
      class="scene-window relative w-full h-full cursor-pointer flex items-center justify-center select-none"
      role="img"
      :aria-label="$t('scene.model')"
    >
      <span class="scene-fallback sr-only">
        {{ $t('scene.room') }}
      </span>
    </div>
  </section>
</template>

