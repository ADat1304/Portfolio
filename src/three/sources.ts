const base = import.meta.env.BASE_URL;
export const sources = {
  workspace: `${base}models/bom-workspace.glb?v=3`,
  bom: `${base}models/bom.glb?v=1`,
  pedestal: `${base}models/pedestal.glb?v=lacquer-1`,
} as const;
