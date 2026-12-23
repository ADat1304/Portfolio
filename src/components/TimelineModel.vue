<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue';

const props = withDefaults(defineProps<{ file: string; label: string; yaw?: number }>(), { yaw: -0.35 });

const canvas = ref<HTMLCanvasElement>();
const status = ref<'loading' | 'ready' | 'failed'>('loading');
let observer: IntersectionObserver | undefined;
let cleanup: (() => void) | undefined;
let setVisible: ((visible: boolean) => void) | undefined;
let visible = false;
let started = false;
let disposed = false;

async function start(element: HTMLCanvasElement) {
  const [THREE, { GLTFLoader }, { DRACOLoader }, { clay, createMatcap }, { precompile }] = await Promise.all([
    import('three'),
    import('three/addons/loaders/GLTFLoader.js'),
    import('three/addons/loaders/DRACOLoader.js'),
    import('../three/materials'),
    import('../three/compile'),
  ]);
  if (disposed) return;

  const base = import.meta.env.BASE_URL;
  const draco = new DRACOLoader().setDecoderPath(`${base}draco/`);
  const gltf = await new GLTFLoader().setDRACOLoader(draco)
    .loadAsync(`${base}models/${props.file}`)
    .finally(() => draco.dispose());
  if (disposed) return;

  const renderer = new THREE.WebGLRenderer({ canvas: element, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));

  const matcap = createMatcap(true);
  const model = gltf.scene;
  model.traverse(object => {
    if (!(object instanceof THREE.Mesh)) return;
    const { color, map } = object.material;
    object.material.dispose();
    object.material = clay(color, matcap, map);
  });

  const box = new THREE.Box3().setFromObject(model);
  const size = box.getSize(new THREE.Vector3());
  model.position.sub(box.getCenter(new THREE.Vector3()));
  const pivot = new THREE.Group().add(model);
  const scene = new THREE.Scene().add(pivot);
  const camera = new THREE.PerspectiveCamera(28);

  const render = () => renderer.render(scene, camera);
  const resize = () => {
    const { clientWidth: width, clientHeight: height } = element;
    if (!width || !height) return;
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    const reach = Math.max(size.y, size.x / camera.aspect) / 2;
    const distance = reach * 1.2 / Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) + size.z / 2;
    camera.position.set(0, distance * 0.16, distance);
    camera.near = distance / 100;
    camera.far = distance * 4;
    camera.lookAt(0, 0, 0);
    camera.updateProjectionMatrix();
    render();
  };
  const resizeObserver = new ResizeObserver(resize);

  // Sway instead of a full turn, so the school name stays readable.
  const pose = (time: number) => { pivot.rotation.y = props.yaw + Math.sin(time / 2600) * 0.3; };
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  cleanup = () => {
    resizeObserver.disconnect();
    renderer.setAnimationLoop(null);
    model.traverse(object => {
      if (!(object instanceof THREE.Mesh)) return;
      object.geometry.dispose();
      object.material.map?.dispose();
      object.material.dispose();
    });
    matcap.dispose();
    renderer.dispose();
  };

  // Shaders compile in the background; drawing first would freeze the page in the middle of a swipe.
  await precompile(renderer, [scene], camera);
  if (disposed) return;
  pose(0);
  resizeObserver.observe(element);
  setVisible = value => renderer.setAnimationLoop(value && !reduced.matches
    ? time => { pose(time); render(); }
    : null);
  setVisible(visible);
  status.value = 'ready';
}

onMounted(() => {
  // Load only when the section is near, so the hero is not slowed down.
  observer = new IntersectionObserver(entries => {
    visible = entries[entries.length - 1]!.isIntersecting;
    setVisible?.(visible);
    if (!visible || started) return;
    started = true;
    start(canvas.value!).catch(error => {
      console.error(`Timeline model ${props.file} failed:`, error);
      cleanup?.();
      if (!disposed) status.value = 'failed';
    });
  }, { rootMargin: '300px' });
  observer.observe(canvas.value!);
});

onUnmounted(() => {
  disposed = true;
  observer?.disconnect();
  cleanup?.();
});
</script>

<template>
  <canvas
    ref="canvas"
    role="img"
    :aria-label="$t('timeline.model', { name: label })"
    class="absolute inset-0 w-full h-full transition-opacity duration-500"
    :class="status === 'ready' ? 'opacity-100' : 'opacity-0'"
  />
  <span v-if="status === 'failed'" class="relative text-center font-semibold text-portfolio-base">{{ label }}</span>
</template>
