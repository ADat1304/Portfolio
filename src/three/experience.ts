import {
  AnimationMixer, CanvasTexture, DirectionalLight, HemisphereLight, type MeshMatcapMaterial, PCFSoftShadowMap, Box3, Color, Group, Material, Mesh, MeshBasicMaterial, Object3D, OrthographicCamera,
  PerspectiveCamera, PlaneGeometry, Raycaster, Scene, SkinnedMesh, Vector2, Vector3, WebGLRenderer,
  WebGLRenderTarget, SRGBColorSpace, NoToneMapping, ShaderMaterial,
} from 'three';
import { clone as cloneSkeleton } from 'three/addons/utils/SkeletonUtils.js';
import { WorkspaceAnimation, type WorkspaceClip } from './workspace-animation';
import { Resources } from './resources';
import { WorkspaceScreens } from './workspace-screens';
import { introScroll, introTransition, smooth } from './scroll-story';
import { clay, createMatcap, reveal, woodFloor, grayWall } from './materials';
import { precompile } from './compile';
import { createDaylight } from './daylight';
import { i18n } from '../i18n';

const { t, locale } = i18n.global;

type Kind = 'workspace' | 'about';
interface Stage {
  element: HTMLElement; kind: Kind; scene: Scene; camera: PerspectiveCamera; width: number;
  animation?: WorkspaceAnimation; mixer?: AnimationMixer; model: Group; height: number; distance: number;
  screens?: WorkspaceScreens;
  origin: Vector3;
}

export class Experience {
  private renderer: WebGLRenderer;
  private resources = new Resources();
  private stages: Stage[] = [];
  private matcap = createMatcap();
  private shadowLights: DirectionalLight[] = [];
  private revealMaterials: ShaderMaterial[] = [];
  private screenCanvas?: HTMLCanvasElement;
  private screenTexture?: CanvasTexture;
  private lastScreen = '';
  private target = new WebGLRenderTarget(512, 512);
  private composite = new Scene();
  private compositeCamera = new OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private materials = new Set<Material>();
  private raf = 0;
  private disposed = false;
  private hidden = document.hidden;
  private reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  private ray = new Raycaster();
  private listeners: (() => void)[] = [];
  private lastTick = 0;
  private viewWidth = 0;
  private viewHeight = 0;
  private notify: (message: string) => void;
  private daylight?: ReturnType<typeof createDaylight>;

  constructor(canvas: HTMLCanvasElement, notify: (message: string) => void) {
    this.notify = notify;
    this.renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
    this.renderer.outputColorSpace = SRGBColorSpace;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = PCFSoftShadowMap;
    this.renderer.toneMapping = NoToneMapping;
    this.renderer.autoClear = false;
    const overlay = new MeshBasicMaterial({ map: this.target.texture, transparent: true, depthTest: false, depthWrite: false });
    this.materials.add(overlay);
    this.composite.add(new Mesh(new PlaneGeometry(2, 2), overlay));
    this.listen(document, 'visibilitychange', () => { this.hidden = document.hidden; });
    this.listen(canvas, 'webglcontextlost', (event) => {
      event.preventDefault();
      this.notify(t('scene.contextLost'));
    });
  }

  private listen(target: EventTarget, event: string, callback: EventListener) {
    target.addEventListener(event, callback);
    this.listeners.push(() => target.removeEventListener(event, callback));
  }

  async init(progress: (value: number) => void) {
    const loaded = await this.resources.load(progress);
    if (this.disposed) {
      for (const resource of Object.values(loaded)) this.disposeTree(resource.scene);
      return;
    }
    const materialCache = new Map<Material, Material>();
    const stage_mixers = new Map<Group, AnimationMixer>();
    for (const resource of Object.values(loaded)) resource.scene.traverse(object => {
      if (!(object instanceof Mesh)) return;
      const convert = (original: Material) => {
        if (!materialCache.has(original)) {
          const color = 'color' in original ? (original.color as Color) : new Color('#d8b98e');
          const matName = (original.name || '').toLowerCase();
          const objName = (object.name || '').toLowerCase();
          const isWall = matName.includes('wall') || objName.includes('wall');
          const isFloor = matName.includes('floor');
          const next = resource === loaded.workspace
            ? isFloor || objName.includes('plinth') ? woodFloor(color) : isWall ? grayWall(color) : original.clone()
            : clay(color, this.matcap, (original as MeshMatcapMaterial).map);
          next.name = original.name;
          materialCache.set(original, next);
          this.materials.add(next);
          original.dispose();
        }
        return materialCache.get(original)!;
      };
      object.material = Array.isArray(object.material) ? object.material.map(convert) : convert(object.material);
    });
    for (const kind of ['workspace', 'about'] as Kind[]) {
      const element = document.querySelector<HTMLElement>(`[data-scene="${kind}"]`);
      if (!element) continue;
      const source = kind === 'workspace' ? loaded.workspace : loaded.bom;
      const model = cloneSkeleton(source.scene) as Group;
      if (kind !== 'workspace') {
        if (source.animations.length > 0) {
          const mixer = new AnimationMixer(model);
          mixer.clipAction(source.animations[0]!).play();
          mixer.update(0);
          stage_mixers.set(model, mixer);
        }
        // Raw glTF POSITION accessors are already in character Y-up space (-0.024 .. 2.208).
        const charBounds = new Box3();
        model.traverse(obj => {
          if (obj instanceof Mesh) {
            obj.geometry.computeBoundingBox();
            if (obj.geometry.boundingBox) charBounds.union(obj.geometry.boundingBox);
          }
        });
        const pedestal = cloneSkeleton(loaded.pedestal.scene) as Group;
        pedestal.position.y = charBounds.isEmpty() ? 0 : charBounds.min.y;
        model.add(pedestal);
      }
      let bounds = new Box3().setFromObject(model);
      if (kind !== 'workspace') {
        const trueBox = new Box3();
        model.updateMatrixWorld(true);
        model.traverse(obj => {
          if (obj instanceof Mesh) {
            obj.geometry.computeBoundingBox();
            if (obj.geometry.boundingBox) {
              const b = obj.geometry.boundingBox.clone();
              if (!(obj instanceof SkinnedMesh)) b.applyMatrix4(obj.matrixWorld);
              trueBox.union(b);
            }
          }
        });
        if (!trueBox.isEmpty()) bounds = trueBox;
      }
      if (kind === 'workspace') {
        const deskBox = new Box3();
        model.traverse(obj => {
          if (obj instanceof Mesh && !/wall|plinth|decor/i.test(obj.name)) {
            deskBox.expandByObject(obj);
          }
        });
        if (!deskBox.isEmpty()) bounds = deskBox;
      }
      const center = bounds.getCenter(new Vector3());
      const size = bounds.getSize(new Vector3());
      model.position.sub(center);
      if (kind === 'about') {
        const cache = new Map<Material, ShaderMaterial>();
        const screenMaterial = this.getPedestalScreenMaterial();
        model.traverse(object => {
          if (!(object instanceof Mesh)) return;
          if (object.name.includes('SM_Pedestal_Screen')) {
            object.material = screenMaterial;
            return;
          }
          const convert = (original: Material) => {
            if (!cache.has(original)) {
              const color = 'color' in original ? original.color as Color : new Color('#d8b98e');
              const material = reveal(color, this.matcap, size.y, (original as MeshMatcapMaterial).map);
              cache.set(original, material);
              this.revealMaterials.push(material);
              this.materials.add(material);
            }
            return cache.get(original)!;
          };
          object.material = Array.isArray(object.material) ? object.material.map(convert) : convert(object.material);
        });
      }
      const scene = new Scene();
      scene.add(model);
      if (kind === 'workspace') {
        scene.add(new HemisphereLight(0xf2efff, 0x827279, 0.95));
        const overhead = new DirectionalLight(0xffefd9, 1.65);
        const span = Math.max(size.x, size.y, size.z);
        overhead.position.set(-span * 0.15, span * 2, span * 0.2);
        overhead.target.position.set(0, -size.y * 0.25, 0);
        overhead.castShadow = true;
        overhead.shadow.mapSize.set(2048, 2048);
        overhead.shadow.camera.left = -span;
        overhead.shadow.camera.right = span;
        overhead.shadow.camera.top = span;
        overhead.shadow.camera.bottom = -span;
        overhead.shadow.camera.near = 0.1;
        overhead.shadow.camera.far = span * 5;
        overhead.shadow.bias = -0.00015;
        overhead.shadow.normalBias = 0.012;
        overhead.shadow.camera.updateProjectionMatrix();
        model.traverse(object => {
          if (!(object instanceof Mesh)) return;
          // Walls receive shadows without blocking the room's overhead light.
          object.castShadow = !object.name.toLowerCase().includes('wall');
          object.receiveShadow = true;
        });
        scene.add(overhead, overhead.target);
        this.shadowLights.push(overhead);
        this.daylight = createDaylight(scene);
      }
      const camera = new PerspectiveCamera(32, 1, 0.05, 100);
      const stage: Stage = { element, kind, model, scene, camera, width: size.x, height: size.y, distance: Math.max(size.x, size.y, size.z) * 1.65, origin: model.position.clone() };
      if (kind === 'workspace') {
        stage.screens = new WorkspaceScreens(model, Math.min(8, this.renderer.capabilities.getMaxAnisotropy()));
        stage.animation = new WorkspaceAnimation(model, loaded.workspace.animations, this.reduced.matches);
        model.traverse(object => { if (object instanceof Mesh) object.frustumCulled = false; });
      } else if (stage_mixers.has(model)) {
        stage.mixer = stage_mixers.get(model);
        model.traverse(object => { if (object instanceof Mesh) object.frustumCulled = false; });
      }
      this.stages.push(stage);
      this.listen(element, 'click', event => {
        if (kind === 'about') return;
        const rect = element.getBoundingClientRect();
        const e = event as MouseEvent;
        const pointer = new Vector2((e.clientX - rect.left) / rect.width * 2 - 1, -(e.clientY - rect.top) / rect.height * 2 + 1);
        camera.updateMatrixWorld();
        this.ray.setFromCamera(pointer, camera);
        const hit = this.ray.intersectObject(model, true)[0];
        if (!hit) return;
        let target: Object3D | null = hit.object;
        let isMonitor = false;
        while (target) {
          if (target.name.toLowerCase().includes('monitor')) isMonitor = true;
          target = target.parent;
        }
        if (isMonitor) {
          document.getElementById('projects')?.scrollIntoView({ behavior: this.reduced.matches ? 'instant' : 'smooth' });
          this.notify(t('scene.openProjects'));
        } else {
          stage.animation?.play('wave');
          this.notify(t('scene.hello'));
        }
      });
    }
    this.listen(window, 'deki:animation', event => {
      const clip = (event as CustomEvent<WorkspaceClip>).detail;
      if (clip === 'wave' || clip === 'typing') this.playWorkspace(clip);
    });
    await Promise.all(this.stages.map(stage => stage.screens?.ready));
    if (this.disposed) return;
    progress(82);
    this.resize();
    const [workspace, about] = (['workspace', 'about'] as const).map(kind => this.stages.find(stage => stage.kind === kind));
    if (workspace && about) {
      await precompile(this.renderer, [workspace.scene, about.scene, this.composite], workspace.camera);
      if (this.disposed) return;
      // The fading room is drawn into a target, and that needs its own shader variants.
      this.renderer.setRenderTarget(this.target);
      await precompile(this.renderer, [workspace.scene], workspace.camera);
      if (this.disposed) return;
      // Run every pass of the intro once behind the loader, so the first swipe has nothing left to prepare.
      this.renderer.render(workspace.scene, workspace.camera);
      this.renderer.setRenderTarget(null);
      this.renderer.render(this.composite, this.compositeCamera);
      this.renderer.render(about.scene, about.camera);
    }
    progress(100);
    this.listen(window, 'resize', () => this.resize());
    this.tick();
  }

  setDaylight(day: boolean) {
    this.daylight?.(day);
  }

  playWorkspace(clip: WorkspaceClip) {
    this.stages.find(stage => stage.kind === 'workspace')?.animation?.play(clip);
  }

  private getPedestalScreenMaterial() {
    if (!this.screenTexture) {
      this.screenCanvas = document.createElement('canvas');
      this.screenCanvas.width = 512;
      this.screenCanvas.height = 256;
      this.screenTexture = new CanvasTexture(this.screenCanvas);
      this.screenTexture.colorSpace = SRGBColorSpace;
      this.drawPedestalScreen(0);
    }
    const mat = new MeshBasicMaterial({ map: this.screenTexture });
    this.materials.add(mat);
    return mat;
  }

  private drawPedestalScreen(percent: number) {
    const screen = `${percent} ${locale.value}`;
    if (!this.screenCanvas || !this.screenTexture || this.lastScreen === screen) return;
    this.lastScreen = screen;
    const ctx = this.screenCanvas.getContext('2d')!;
    const w = this.screenCanvas.width;
    const h = this.screenCanvas.height;

    const grad = ctx.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, '#3a0f12');
    grad.addColorStop(1, '#1c0709');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, w, h);

    ctx.fillStyle = 'rgba(255, 196, 110, 0.05)';
    for (let y = 0; y < h; y += 6) ctx.fillRect(0, y, w, 2);

    ctx.strokeStyle = 'rgba(255, 190, 96, 0.5)';
    ctx.lineWidth = 4;
    ctx.strokeRect(10, 10, w - 20, h - 20);

    const unlocked = Math.min(4, Math.floor(percent / 25));
    ctx.font = '700 18px "JetBrains Mono", monospace';
    ctx.textAlign = 'center';
    ctx.fillStyle = percent > 0 ? '#ffd27a' : '#c98f63';
    ctx.fillText(
      `● ${t(percent >= 100 ? 'scene.lampsOn' : percent > 0 ? 'scene.lampsLighting' : 'scene.lampsOff')} [${unlocked}/4]`,
      w / 2,
      44
    );

    const digits = `${String(percent).padStart(3, '0')}%`;
    ctx.font = '800 104px "JetBrains Mono", monospace';
    ctx.shadowColor = 'rgba(255, 160, 60, 0.75)';
    ctx.shadowBlur = 18;
    ctx.fillStyle = '#fff1d2';
    ctx.fillText(digits, w / 2, 154);
    ctx.shadowBlur = 0;

    const barX = 42;
    const barY = 192;
    const totalW = w - 84;
    const gap = 10;
    const segW = (totalW - gap * 3) / 4;
    const barH = 18;

    for (let i = 0; i < 4; i++) {
      const sx = barX + i * (segW + gap);
      ctx.fillStyle = 'rgba(255, 196, 110, 0.16)';
      ctx.fillRect(sx, barY, segW, barH);

      const segRatio = Math.max(0, Math.min(1, (percent - i * 25) / 25));
      if (segRatio > 0) {
        ctx.fillStyle = segRatio >= 1 ? '#ffc65c' : '#e8792f';
        ctx.fillRect(sx, barY, Math.round(segW * segRatio), barH);
      }
    }

    this.screenTexture.needsUpdate = true;
  }

  private resize() {
    // The canvas is as tall as the largest viewport, so a phone's address bar coming and going changes nothing here.
    const { clientWidth, clientHeight } = this.renderer.domElement;
    if (clientWidth === this.viewWidth && clientHeight === this.viewHeight) return;
    this.viewWidth = clientWidth;
    this.viewHeight = clientHeight;
    this.renderer.setSize(clientWidth, clientHeight, false);
  }

  private tick = () => {
    if (this.disposed) return;
    this.raf = requestAnimationFrame(this.tick);
    const now = performance.now();
    const delta = this.lastTick ? Math.min((now - this.lastTick) / 1000, 0.1) : 0;
    this.lastTick = now;
    if (this.hidden) return;
    const time = this.reduced.matches ? 0 : performance.now() / 1000;
    const story = introScroll.active && !this.reduced.matches;
    const transition = introTransition(introScroll.progress);
    const revealRatio = story ? transition.reveal : 1;
    const nextPercent = Math.round(revealRatio * 100);
    this.drawPedestalScreen(nextPercent);
    for (const material of this.revealMaterials) {
      material.uniforms.uTime!.value = time;
      // The light sinks back to the feet on the way out; the board keeps its 100%.
      material.uniforms.uProgress!.value = story ? revealRatio - transition.dusk : revealRatio;
    }
    const height = this.viewHeight;
    const visible = this.stages.filter(({ element, kind }) => {
      const rect = element.getBoundingClientRect();
      if (rect.bottom <= 0 || rect.top >= height || rect.width === 0 || rect.height === 0) return false;
      if (!story) return true;
      return kind === 'workspace' ? transition.room < 1 : transition.portrait > 0 && transition.exit < 1;
    });
    // Past the intro there is nothing to draw: a full-screen layer would only slow the rest of the page down.
    this.renderer.domElement.style.visibility = visible.length ? '' : 'hidden';
    if (!visible.length) return;
    this.renderer.setScissorTest(false);
    this.renderer.setClearColor(0x000000, 0);
    this.renderer.clear();
    for (const stage of visible) {
      const rect = stage.element.getBoundingClientRect();
      stage.animation?.update(delta, this.reduced.matches);
      if (!this.reduced.matches) stage.mixer?.update(delta);
      const { camera, model, kind } = stage;
      // Only the portrait is on screen while it fades, so the whole canvas can fade at full resolution.
      this.renderer.domElement.style.opacity = String(story && kind === 'about' ? 1 - transition.exit : 1);
      model.position.copy(stage.origin);
      model.scale.setScalar(kind === 'about' ? 0.9 : 1);
      if (kind === 'about') model.position.multiplyScalar(0.9);
      camera.aspect = rect.width / rect.height;
      camera.updateProjectionMatrix();
      const fit = Math.max(1, 1 / camera.aspect);
      // A portrait viewport needs a gentler fit than 1 / aspect.
      const halfFov = Math.tan(camera.fov * Math.PI / 360);
      const distance = kind === 'about'
        ? Math.max(stage.height / (2 * halfFov), stage.width / (2 * halfFov * camera.aspect)) * 1.24
        : stage.distance * Math.sqrt(fit);
      // The greeting faces -X/+Z in glTF (confirmed from the shoulder bones).
      const angle = kind === 'about' ? Math.PI : -Math.PI / 4 + (story ? transition.room * 0.32 : 0);
      const heightRatio = kind === 'about' ? 0.17 : 0.16;
      camera.position.set(Math.sin(angle) * distance, distance * heightRatio, Math.cos(angle) * distance);
      camera.lookAt(0, kind === 'workspace' ? -stage.height * 0.04 : -stage.height * 0.02, 0);
      model.rotation.y = 0;
      if (story && kind === 'workspace') {
        model.scale.setScalar(1 - transition.room * 0.32);
        model.position.copy(stage.origin).multiplyScalar(model.scale.x);
        model.position.y += transition.room * stage.height * 0.9;
        model.rotation.y += transition.room * 0.18;
      }
      if (story && kind === 'about') {
        model.scale.setScalar(0.81 + transition.portrait * 0.09);
        // Scale around the centered model, rather than its exported origin.
        model.position.copy(stage.origin).multiplyScalar(model.scale.x);
        model.position.y -= (1 - transition.portrait) * stage.height * 0.08;
        model.rotation.y = (transition.reveal - 1) * 0.7 + transition.turn * 1.6;
      }
      const fadingRoom = story && kind === 'workspace' && transition.room > 0;
      if (fadingRoom) {
        const targetWidth = Math.min(1024, Math.round(rect.width * this.renderer.getPixelRatio()));
        const targetHeight = Math.min(1024, Math.round(rect.height * this.renderer.getPixelRatio()));
        if (this.target.width !== targetWidth || this.target.height !== targetHeight) this.target.setSize(targetWidth, targetHeight);
        this.renderer.setRenderTarget(this.target);
        this.renderer.setScissorTest(false);
        this.renderer.setClearColor(0x000000, 0);
        this.renderer.clear();
        this.renderer.render(stage.scene, camera);
        this.renderer.setRenderTarget(null);
        this.renderer.setViewport(rect.left, height - rect.bottom, rect.width, rect.height);
        this.renderer.setScissor(rect.left, Math.max(0, height - rect.bottom), rect.width, Math.min(height, rect.bottom) - Math.max(0, rect.top));
        this.renderer.setScissorTest(true);
        // Fade the workspace into the centered portrait's backdrop.
        const overlay = (this.composite.children[0] as Mesh).material as MeshBasicMaterial;
        overlay.opacity = 1 - smooth((transition.room - 0.15) / 0.85);
        this.renderer.render(this.composite, this.compositeCamera);
      } else {
        this.renderer.setViewport(rect.left, height - rect.bottom, rect.width, rect.height);
        this.renderer.setScissor(rect.left, Math.max(0, height - rect.bottom), rect.width, Math.min(height, rect.bottom) - Math.max(0, rect.top));
        this.renderer.setScissorTest(true);
        this.renderer.render(stage.scene, camera);
      }
    }
  };

  private disposeTree(root: Object3D) {
    root.traverse(object => {
      if (!(object instanceof Mesh)) return;
      if (object instanceof SkinnedMesh) object.skeleton.dispose();
      object.geometry.dispose();
      for (const material of Array.isArray(object.material) ? object.material : [object.material]) material.dispose();
    });
  }

  destroy() {
    this.disposed = true;
    cancelAnimationFrame(this.raf);
    for (const cleanup of this.listeners) cleanup();
    for (const stage of this.stages) {
      stage.animation?.dispose();
      stage.mixer?.stopAllAction();
      stage.mixer?.uncacheRoot(stage.model);
      stage.screens?.dispose();
      this.disposeTree(stage.scene);
    }
    this.disposeTree(this.composite);
    for (const material of this.materials) material.dispose();
    this.screenTexture?.dispose();
    this.matcap.dispose();
    for (const light of this.shadowLights) light.shadow.dispose();
    this.target.dispose();
    this.renderer.dispose();
  }
}
