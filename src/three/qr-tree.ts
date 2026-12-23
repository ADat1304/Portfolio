import {
  CanvasTexture, CatmullRomCurve3, CircleGeometry, Color, ConeGeometry, DoubleSide, Euler, Float32BufferAttribute, Group,
  ImageLoader, IcosahedronGeometry, InstancedMesh, MathUtils, Mesh, MeshBasicMaterial, Object3D, PerspectiveCamera,
  PlaneGeometry, Quaternion, Scene, TubeGeometry, Vector3, WebGLRenderer, type BufferGeometry, type Material,
} from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { precompile } from './compile';
import { clay, createMatcap } from './materials';
import { smooth } from './scroll-story';

const MODULES = 33; // every *-qr.svg: 25 modules plus a quiet zone of 4 on each side
const UNIT = 0.16;
const HALF = MODULES * UNIT / 2;
const FLOWERS = 4600;
const SINK = 0.3; // how far below 0 `amount` goes while one tree shrinks away and the next one grows

type Point = readonly [number, number, number];
interface Species {
  trunk: readonly Point[];
  clouds: readonly (readonly [...Point, radius: number])[];
  bark: string;
  heart: string; // the dark inside of a cloud
  shades: readonly [string, string, string]; // from shadow to light
  leaf?: string; // sprinkled between the blossoms
  petals: boolean; // five petals, or a plain leaf
  center: Point; // rgb, multiplies the shade
  ink: readonly [tile: string, from: string, to: string]; // dark enough for QR readers on cream paper
}
const TREES = {
  green: {
    trunk: [[0, 0, 0], [0.08, 0.8, 0], [-0.06, 1.6, 0.04], [0.05, 2.5, 0], [0, 3.4, 0]],
    clouds: [
      [0, 3.9, 0, 1.35], [-1.15, 3.35, 0.4, 0.98], [1.2, 3.4, 0.15, 1], [0.2, 3.2, 1.15, 0.9], [-0.2, 3.35, -1.15, 0.95],
      [0, 4.85, 0, 0.9], [-0.75, 4.45, 0.45, 0.8], [0.8, 4.5, -0.3, 0.8],
    ],
    bark: '#6a4a35', heart: '#24613a', shades: ['#2b7a45', '#5cb85c', '#c9f29b'], petals: false, center: [0.72, 0.85, 0.7],
    ink: ['#1d7a3c', '#24873f', '#3f9f4c'],
  },
  peach: {
    trunk: [[0, 0, 0], [0.28, 0.7, 0.05], [-0.18, 1.5, 0.1], [0.2, 2.3, 0], [0, 3.3, 0]],
    clouds: [
      [0, 4.35, 0, 1.1], [-1.4, 3.8, 0.25, 0.95], [1.45, 3.95, -0.1, 0.98], [0.5, 3.6, 1.3, 0.85], [-0.5, 3.8, -1.3, 0.9],
      [-2.25, 3, -0.3, 0.62], [2.35, 3.1, 0.35, 0.66], [-0.95, 3, 1.3, 0.55], [0.95, 4.8, -0.5, 0.7], [-0.75, 4.8, 0.3, 0.72],
    ],
    bark: '#6b4038', heart: '#c9648c', shades: ['#c4527f', '#ff9dbd', '#fff0f4'], petals: true, center: [0.85, 0.42, 0.56],
    ink: ['#b3124f', '#c2185b', '#e2467f'],
  },
  // Mai: a winding bonsai trunk with separate tiers.
  mai: {
    trunk: [[0, 0, 0], [-0.4, 0.6, 0.05], [0.3, 1.4, 0], [-0.22, 2.3, 0.1], [0.15, 3.3, 0], [0, 4.3, 0]],
    clouds: [
      [-1.95, 2.3, 0.2, 0.68], [1.95, 2.6, -0.2, 0.72], [0.35, 2.2, 1.6, 0.58], [-0.2, 2.6, -1.6, 0.62],
      [-1.25, 3.45, 0.35, 0.72], [1.3, 3.7, 0.25, 0.7], [0.1, 3.6, -1.15, 0.6], [0.2, 3.35, 1.1, 0.55], [-0.25, 4.5, 0.1, 0.78], [0.5, 4.95, 0, 0.5],
    ],
    bark: '#5a3d2b', heart: '#bd8210', shades: ['#e0a00c', '#ffd91f', '#fff89c'], leaf: '#5f9e3a', petals: true, center: [0.92, 0.5, 0.3],
    ink: ['#a86400', '#b87000', '#d08a00'],
  },
} satisfies Record<string, Species>;

/** Reads which modules are dark from the picture itself, so the tree and the flat code cannot disagree. */
async function readModules(url: string) {
  const image = await new ImageLoader().loadAsync(url);
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = image.width;
  const context = canvas.getContext('2d')!;
  context.drawImage(image, 0, 0);
  const cell = image.width / MODULES;
  const { data } = context.getImageData(0, 0, image.width, image.width);
  const dark: { x: number; z: number }[] = [];
  for (let row = 0; row < MODULES; row++) for (let column = 0; column < MODULES; column++) {
    const pixel = (Math.floor((row + 0.5) * cell) * image.width + Math.floor((column + 0.5) * cell)) * 4;
    if (data[pixel]! < 128) dark.push({ x: column - (MODULES - 1) / 2, z: row - (MODULES - 1) / 2 });
  }
  return dark;
}

/** One disc: five petals with a wavy rim, or a narrow leaf. The centre is deeper. */
function petalGeometry({ petals, center }: Species) {
  const geometry = new CircleGeometry(1, 20);
  const position = geometry.attributes.position!;
  const colors: number[] = [];
  for (let i = 0; i < position.count; i++) {
    const x = position.getX(i), y = position.getY(i);
    const radius = petals ? 0.5 + 0.5 * Math.abs(Math.cos(Math.atan2(y, x) * 2.5)) : 1;
    position.setXYZ(i, x * radius * (petals ? 1 : 0.55), y * radius, i ? 0.22 : 0);
    colors.push(...(i ? [1, 1, 1] : center));
  }
  geometry.setAttribute('color', new Float32BufferAttribute(colors, 3));
  return geometry;
}

function taperedTube(points: Vector3[], from: number, to: number) {
  const curve = new CatmullRomCurve3(points);
  const segments = 24, sides = 9;
  const geometry = new TubeGeometry(curve, segments, 1, sides);
  const position = geometry.attributes.position!;
  const vertex = new Vector3();
  for (let i = 0; i < position.count; i++) {
    const t = Math.floor(i / (sides + 1)) / segments;
    const center = curve.getPointAt(t);
    // The flare at the very bottom reads as roots.
    vertex.fromBufferAttribute(position, i).sub(center).multiplyScalar(MathUtils.lerp(from, to, t) * (1 + 0.6 * Math.max(0, 1 - t * 8))).add(center);
    position.setXYZ(i, vertex.x, vertex.y, vertex.z);
  }
  return geometry;
}

/** QR gardens with one kind of tree each. `reveal(true, i)` drops the blossoms of tree `i` onto its code and looks straight down. */
export async function createQrTree(canvas: HTMLCanvasElement, codes: readonly { qr: string; tree: keyof typeof TREES }[]) {
  const modules = await Promise.all(codes.map(({ qr }) => readModules(qr)));
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));

  // Seeded, so every visitor gets the same trees.
  let seed = 11;
  const random = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const spread = (size: number) => (random() - 0.5) * size;

  const scene = new Scene();
  const matcap = createMatcap(true);
  const pose = new Object3D();
  const instances = <M extends Material>(geometry: BufferGeometry, material: M, count: number, place: (index: number) => Color) => {
    const mesh = new InstancedMesh(geometry, material, count);
    for (let i = 0; i < count; i++) {
      const color = place(i);
      pose.updateMatrix();
      mesh.setMatrixAt(i, pose.matrix);
      mesh.setColorAt(i, color);
    }
    mesh.frustumCulled = false;
    return mesh;
  };
  const shaded = () => clay(new Color('#ffffff'), matcap);

  const light = new Vector3(-0.45, 0.8, 0.4).normalize();
  const petal = new MeshBasicMaterial({ vertexColors: true, side: DoubleSide });
  const heart = new IcosahedronGeometry(1, 2);
  // Slightly oversized: any gap between tiles breaks the corner squares for QR readers.
  const tile = new RoundedBoxGeometry(UNIT * 1.04, 0.12, UNIT * 1.04, 2, UNIT * 0.08);
  const blade = new ConeGeometry(0.017, 0.24, 3).translate(0, 0.12, 0);
  const deepGrass = new Color('#2f7a58'), tipGrass = new Color('#9bdc92');
  const moss = ['#3f7d6a', '#4f9476', '#5fa67f'].map(hex => new Color(hex));

  const grow = (tree: keyof typeof TREES, index: number) => {
    const species: Species = TREES[tree];
    const dark = modules[index]!;
    // The middle of the code takes the colour of the tree. 8.3 modules keeps clear of the three corner squares.
    const inner = dark.filter(({ x, z }) => Math.hypot(x, z) < 8.3);
    seed = 11;

    // Wood and the dark hearts of the clouds; both shrink away under the falling blossoms.
    const wood = new Group();
    const bark = clay(new Color(species.bark), matcap);
    const trunk = species.trunk.map(point => new Vector3(...point));
    wood.add(new Mesh(taperedTube(trunk, 0.25, 0.1), bark));
    const trunkCurve = new CatmullRomCurve3(trunk);
    const heartMaterial = new MeshBasicMaterial({ color: species.heart });
    for (const [x, y, z, radius] of species.clouds) {
      const center = new Vector3(x, y, z);
      const start = trunkCurve.getPointAt(MathUtils.clamp((y - 1.4) / 3.4, 0.45, 0.95));
      const middle = start.clone().lerp(center, 0.55).add(new Vector3(spread(0.3), -0.18, spread(0.3)));
      wood.add(new Mesh(taperedTube([start, middle, center], 0.12, 0.04), bark));
      const core = new Mesh(heart, heartMaterial);
      core.position.copy(center);
      core.scale.set(radius * 0.8, radius * 0.56, radius * 0.8);
      wood.add(core);
    }

    const [shadow, main, pale] = species.shades.map(hex => new Color(hex)) as [Color, Color, Color];
    const [tileInk, inkFrom, inkTo] = species.ink.map(hex => new Color(hex)) as [Color, Color, Color];
    const totalArea = species.clouds.reduce((sum, cloud) => sum + cloud[3] ** 2, 0);
    const blossoms = species.clouds.flatMap(([x, y, z, radius]) => Array.from({ length: Math.round(FLOWERS * radius ** 2 / totalArea) }, () => {
      const out = new Vector3(spread(2), spread(2), spread(2)).normalize();
      const reach = radius * (0.82 + random() * 0.26);
      const from = new Vector3(x + out.x * reach, y + out.y * reach * 0.72, z + out.z * reach);
      // Painted light: one shade per flower keeps the crown soft instead of glittering.
      const shade = MathUtils.clamp(0.42 + out.dot(light) * 0.42 + (y - 3.8) * 0.12 + spread(0.24), 0, 1);
      const module = inner[Math.floor(random() * inner.length)]!;
      pose.position.set(0, 0, 0);
      pose.lookAt(out.clone().add(new Vector3(spread(0.9), spread(0.9), spread(0.9))));
      return {
        from, turn: pose.quaternion.clone(), size: 0.075 + random() * 0.055,
        color: species.leaf && random() < 0.14 ? new Color(species.leaf) : shade < 0.5 ? shadow.clone().lerp(main, shade * 2) : main.clone().lerp(pale, shade * 2 - 1),
        to: new Vector3((module.x + spread(0.44)) * UNIT, 0.1 + random() * 0.06, (module.z + spread(0.44)) * UNIT),
        flat: new Quaternion().setFromEuler(new Euler(-Math.PI / 2, 0, random() * 6)),
        ink: inkFrom.clone().lerp(inkTo, random()),
        delay: random() * 0.4, swirl: spread(1.6),
      };
    }));
    const flower = petalGeometry(species);
    const crown = instances(flower, petal, blossoms.length, i => blossoms[i]!.color);
    const carpet = instances(flower, petal, 170, () => {
      const angle = random() * 7, reach = Math.sqrt(random()) * HALF * 0.95;
      pose.position.set(Math.cos(angle) * reach, 0.12, Math.sin(angle) * reach);
      pose.rotation.set(-Math.PI / 2 + spread(0.4), spread(0.4), random() * 6);
      pose.scale.setScalar(0.04 + random() * 0.035);
      return main.clone().lerp(pale, random());
    });
    const drift = Array.from({ length: 30 }, () => ({ x: spread(5.4), z: spread(4), phase: random(), size: 0.04 + random() * 0.03 }));
    const falling = instances(flower, petal, drift.length, () => main);

    // Every dark module is a tuft of grass on moss: seen from above, the lawn itself is the code.
    const stones = dark.map(module => ({
      garden: moss[Math.floor(random() * moss.length)]!,
      ink: inner.includes(module) ? tileInk : new Color('#14522f'),
    }));
    const tiles = instances(tile, shaded(), dark.length, i => {
      pose.position.set(dark[i]!.x * UNIT, 0.03, dark[i]!.z * UNIT);
      pose.rotation.set(0, 0, 0);
      pose.scale.setScalar(1);
      return stones[i]!.garden;
    });
    const lawn = (modules: typeof dark) => instances(blade, shaded(), modules.length * 14, i => {
      const { x, z } = modules[i % modules.length]!;
      pose.position.set((x + spread(0.84)) * UNIT, 0.07, (z + spread(0.84)) * UNIT);
      pose.rotation.set(spread(0.5), random() * 6, spread(0.5));
      pose.scale.set(1, 0.5 + random() * 0.7, 1);
      return deepGrass.clone().lerp(tipGrass, random());
    });
    const innerGrass = lawn(inner);
    const outerGrass = lawn(dark.filter(module => !inner.includes(module)));

    const plant = new Group().add(wood, crown);
    const bed = new Group().add(tiles, innerGrass, outerGrass, carpet);
    const group = new Group().add(plant, bed, falling);
    group.visible = index === 0;
    scene.add(group);
    return { group, plant, bed, wood, blossoms, crown, carpet, drift, falling, stones, tiles, innerGrass, outerGrass };
  };
  // One step per frame: all of it at once would freeze a phone in the middle of a swipe.
  const nextFrame = () => new Promise(requestAnimationFrame);
  const gardens: ReturnType<typeof grow>[] = [];
  for (const [index, { tree }] of codes.entries()) {
    await nextFrame();
    gardens.push(grow(tree, index));
  }

  const ground = clay(new Color(), matcap);
  const slab = new Mesh(new RoundedBoxGeometry(HALF * 2, 0.5, HALF * 2, 5, 0.24), ground);
  slab.position.y = -0.25;
  scene.add(slab);

  const shade = document.createElement('canvas');
  shade.width = shade.height = 128;
  const context = shade.getContext('2d')!;
  const gradient = context.createRadialGradient(64, 64, 0, 64, 64, 64);
  gradient.addColorStop(0, '#1b1440');
  gradient.addColorStop(1, '#1b144000');
  context.fillStyle = gradient;
  context.fillRect(0, 0, 128, 128);
  const shadeMap = new CanvasTexture(shade);
  const underTree = new Mesh(new PlaneGeometry(5, 5), new MeshBasicMaterial({ map: shadeMap, transparent: true, depthWrite: false }));
  underTree.rotation.x = -Math.PI / 2;
  underTree.position.y = 0.1;
  scene.add(underTree);

  const camera = new PerspectiveCamera(26, 1, 0.1, 100);
  // Above 1 on purpose: it cancels the matcap's shading so the light modules end up nearly white.
  const stone = new Color('#b9b2dc'), paper = new Color('#fff6f2').multiplyScalar(1.3);
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const day = new Color('#ffffff'), dusk = new Color('#5c9a5c');
  const mixed = new Color();
  let revealed = false, amount = 0, last = 0, shown = NaN;
  let current = 0, wanted = 0;
  let leaving: (typeof gardens)[number] | undefined; // the code whose petals are flying up into the current tree

  const arrange = (progress: number) => {
    const t = Math.max(0, progress);
    const { plant, bed, wood, blossoms, crown, carpet, falling, stones, tiles, innerGrass, outerGrass } = gardens[current]!;
    const grown = smooth(1 + Math.min(0, progress) / SINK);
    plant.scale.setScalar(Math.max(grown, 0.001));
    bed.position.y = (grown - 1) * 0.4;
    if (leaving) {
      // One lawn is underground before the other comes up, so the two codes never mix.
      leaving.bed.position.y = -0.4 * smooth((1 - t) / 0.35);
      bed.position.y = -0.4 * smooth((t - 0.2) / 0.45);
    }
    const landing = leaving?.blossoms ?? blossoms;
    blossoms.forEach(({ from, turn, size, color, delay, swirl }, i) => {
      const { to, flat, ink } = landing[i % landing.length]!;
      const k = smooth((t - delay) / 0.6);
      const arc = Math.sin(k * Math.PI);
      pose.position.lerpVectors(from, to, k);
      pose.position.x += arc * swirl;
      pose.position.z += arc * swirl * 0.6;
      pose.quaternion.slerpQuaternions(turn, flat, k);
      pose.scale.setScalar(MathUtils.lerp(size, UNIT * 0.32, k));
      pose.updateMatrix();
      crown.setMatrixAt(i, pose.matrix);
      crown.setColorAt(i, mixed.lerpColors(color, ink, k));
    });
    crown.instanceMatrix.needsUpdate = crown.instanceColor!.needsUpdate = true;
    stones.forEach(({ garden, ink }, i) => tiles.setColorAt(i, mixed.lerpColors(garden, ink, t)));
    tiles.instanceColor!.needsUpdate = true;
    ground.color.lerpColors(stone, paper, t);
    underTree.material.opacity = 0.6 * (1 - t);
    const left = Math.max(0, 1 - t * 1.7);
    wood.visible = innerGrass.visible = carpet.visible = falling.visible = left > 0;
    wood.scale.setScalar(left);
    innerGrass.scale.y = left;
    // Shorter and darker, so blades stay inside their module and readable against the paper.
    outerGrass.scale.y = 1 - t * 0.6;
    outerGrass.material.color.lerpColors(day, dusk, t);
    carpet.scale.setScalar(0.5 + left / 2);
  };

  const render = (time: number) => {
    const step = Math.min(time - last, 100) / 1900;
    last = time;
    if (wanted !== current && !leaving && amount > 0.99 && !reduced.matches) {
      leaving = gardens[current]!;
      leaving.plant.visible = false;
      gardens[current = wanted]!.group.visible = true;
    }
    // From one tree to another: shrink at double speed, swap, then grow again.
    const changing = wanted !== current;
    const target = leaving ? 0 : changing ? -SINK : Number(revealed);
    amount = reduced.matches ? Number(revealed) : amount + MathUtils.clamp(target - amount, changing ? -step * 2 : -step, step);
    if (leaving && (reduced.matches || amount === 0)) {
      leaving.group.visible = false;
      leaving.plant.visible = true;
      leaving = undefined;
      shown = NaN;
    } else if (changing && (reduced.matches || amount === target)) {
      gardens[current]!.group.visible = false;
      gardens[current = wanted]!.group.visible = true;
      shown = NaN;
    }
    if (amount !== shown) arrange(shown = amount);
    const t = smooth(amount);

    const { drift, falling } = gardens[current]!;
    if (falling.visible) {
      drift.forEach(({ x, z, phase, size }, i) => {
        const fall = (phase + time / 12000) % 1;
        pose.position.set(x + Math.sin(fall * 9 + phase * 6) * 0.35, 4 * (1 - fall) + 0.1, z);
        pose.rotation.set(fall * 14, phase * 6, fall * 9);
        pose.scale.setScalar(size);
        pose.updateMatrix();
        falling.setMatrixAt(i, pose.matrix);
      });
      falling.instanceMatrix.needsUpdate = true;
    }

    const half = Math.tan(MathUtils.degToRad(camera.fov / 2));
    const distance = MathUtils.lerp(Math.max(3.9, 3.95 / camera.aspect), HALF * 1.12 / Math.min(1, camera.aspect), t) / half;
    // Never exactly overhead: lookAt() needs a direction for "up".
    const polar = MathUtils.lerp(1.2, 0.0001, t);
    const yaw = (Math.PI / 4 + (reduced.matches ? 0 : Math.sin(time / 4500) * 0.2)) * (1 - t);
    const targetY = 1.75 * (1 - t);
    camera.position.set(Math.sin(yaw) * Math.sin(polar), Math.cos(polar), Math.cos(yaw) * Math.sin(polar)).multiplyScalar(distance);
    camera.position.y += targetY;
    camera.lookAt(0, targetY, 0);
    renderer.render(scene, camera);
  };

  await nextFrame();
  await precompile(renderer, [scene], camera);
  const resize = new ResizeObserver(() => {
    const { clientWidth: width, clientHeight: height } = canvas;
    if (!width || !height) return;
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    render(last);
  });
  resize.observe(canvas);

  return {
    setVisible: (visible: boolean) => renderer.setAnimationLoop(visible && !reduced.matches ? render : null),
    reveal(value: boolean, code: number) {
      revealed = value;
      wanted = code;
      if (reduced.matches) render(last);
    },
    dispose() {
      resize.disconnect();
      renderer.setAnimationLoop(null);
      scene.traverse(object => {
        if (!(object instanceof Mesh)) return;
        object.geometry.dispose();
        object.material.dispose();
        if (object instanceof InstancedMesh) object.dispose();
      });
      shadeMap.dispose();
      matcap.dispose();
      renderer.dispose();
    },
  };
}
