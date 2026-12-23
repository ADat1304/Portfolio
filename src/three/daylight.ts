import { Color, Light, Mesh, MeshStandardMaterial, type Object3D } from 'three';

// The room by day, keyed by the material and light names in bom-workspace.glb.
const MATERIALS: Record<string, { color: string; emissive?: string }> = {
  'Walls • oat clay': { color: '#fbe6c0', emissive: '#7d6a4b' },
  'Night sky': { color: '#7cc8f0', emissive: '#3d84ad' },
  'Moon glow': { color: '#ffd257', emissive: '#ffb52e' },
  'Lantern red': { color: '#d23a2c', emissive: '#2a0402' },
  Cloud: { color: '#fff8ea' },
};
const LIGHTS: Record<string, number> = { HemisphereLight: 2, DirectionalLight: 1.3, PointLight: 0.25 };

/** Remembers how the room looks at night and returns a switch between the two. */
export function createDaylight(room: Object3D) {
  const switches: ((day: boolean) => void)[] = [];
  const seen = new Set<MeshStandardMaterial>();
  room.traverse(object => {
    if (object instanceof Light) {
      const night = object.intensity;
      switches.push(day => { object.intensity = day ? night * (LIGHTS[object.type] ?? 1) : night; });
    }
    if (!(object instanceof Mesh)) return;
    for (const material of [object.material].flat()) {
      const look = MATERIALS[material.name];
      if (!look || seen.has(material)) continue;
      seen.add(material);
      const night = { color: material.color.clone(), emissive: material.emissive.clone() };
      const noon = { color: new Color(look.color), emissive: new Color(look.emissive ?? '#000000') };
      switches.push(day => {
        material.color.copy((day ? noon : night).color);
        material.emissive.copy((day ? noon : night).emissive);
      });
    }
  });
  return (day: boolean) => switches.forEach(change => change(day));
}
