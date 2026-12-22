uniform float uTime;
uniform float uProgress;
uniform float uMinY;
uniform float uHeight;
uniform vec3 uBaseColor;
uniform sampler2D uMatcap;
varying vec3 vNormal;
varying vec3 vView;
varying vec3 vWorld;
varying vec2 vBaseUv;
#ifdef USE_BASE_MAP
uniform sampler2D uMap;
#endif

void main() {
  vec3 normal = normalize(vNormal);
  if (!gl_FrontFacing) normal *= -1.0;
  vec3 view = normalize(vView);
  vec3 x = normalize(vec3(view.z, 0.0, -view.x));
  vec3 y = cross(view, x);
  vec2 matcapUV = vec2(dot(x, normal), dot(y, normal)) * 0.495 + 0.5;
  vec3 clay = texture2D(uMatcap, matcapUV).rgb * uBaseColor;
  #ifdef USE_BASE_MAP
  clay *= texture2D(uMap, vBaseUv).rgb;
  #endif

  // Lantern light climbs from the feet: moonlit silhouette above the flame edge, full colour below.
  float height = clamp((vWorld.y - uMinY) / max(uHeight, 0.001), 0.0, 1.0);
  float flicker = (sin(vWorld.x * 9.0 + uTime * 2.1) + sin(vWorld.x * 23.0 - uTime * 3.3) * 0.5) * 0.012;
  float boundary = uProgress * 1.3 - 0.15 + flicker;
  float lit = 1.0 - smoothstep(boundary - 0.07, boundary + 0.05, height);
  float edge = exp(-abs(height - boundary) * 38.0) * step(0.001, uProgress) * (1.0 - step(0.999, uProgress));

  float fresnel = pow(1.0 - abs(dot(normal, view)), 2.2);
  vec3 night = clay * vec3(0.05, 0.065, 0.15) + vec3(0.006, 0.01, 0.035) + vec3(0.2, 0.3, 0.75) * fresnel * 0.55;
  vec3 warm = clay + vec3(1.0, 0.55, 0.2) * fresnel * 0.16;
  gl_FragColor = vec4(mix(night, warm, lit) + vec3(1.0, 0.52, 0.12) * edge * 0.95, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
