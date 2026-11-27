#version 450
// A glTF metallic-roughness material lit by one directional light and the
// sky: GGX specular with Smith shadowing and Schlick's Fresnel, Lambert
// diffuse, a hemisphere of ambient light, emission, then ACES tone
// mapping into the sRGB the window shows. Normal maps are applied in a
// frame made from screen-space derivatives, so meshes need no tangents.
// The sun's light is shadowed by three cascaded shadow maps side by side
// in one atlas, each filtered over nine texels.
layout(location = 0) in vec3 v_world;
layout(location = 1) in vec3 v_normal;
layout(location = 2) in vec2 v_uv;

layout(set = 0, binding = 0) uniform Frame {
  mat4 view_proj;
  vec4 eye;
  vec4 light_dir;
  vec4 light_color;
  vec4 ambient;
  // Each shadow cascade's view from the light, where each ends along the
  // camera's view, and which way the camera looks.
  mat4 light_vp[3];
  vec4 cascade_ends;
  vec4 view_dir;
} frame;

// Depths as the sun sees them; compared here rather than by the sampler,
// which not every Vulkan implementation allows.
layout(set = 0, binding = 1) uniform sampler2D shadow_map;

layout(set = 1, binding = 0) uniform sampler2D base_tex;
layout(set = 1, binding = 1) uniform sampler2D metal_rough_tex;
layout(set = 1, binding = 2) uniform sampler2D normal_tex;
layout(set = 1, binding = 3) uniform sampler2D emissive_tex;

// `params`: metallic, roughness, normal scale, and 1 when there is a
// normal texture.
layout(push_constant) uniform Push {
  mat4 model;
  vec4 base;
  vec4 emissive;
  vec4 params;
} pc;

layout(location = 0) out vec4 frag;

const float PI = 3.14159265;

vec3 mapped_normal(vec3 n) {
  vec3 dp1 = dFdx(v_world);
  vec3 dp2 = dFdy(v_world);
  vec2 duv1 = dFdx(v_uv);
  vec2 duv2 = dFdy(v_uv);
  vec3 dp2perp = cross(dp2, n);
  vec3 dp1perp = cross(n, dp1);
  vec3 t = dp2perp * duv1.x + dp1perp * duv2.x;
  vec3 b = dp2perp * duv1.y + dp1perp * duv2.y;
  float scale = inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-12));
  vec3 m = texture(normal_tex, v_uv).xyz * 2.0 - 1.0;
  m.xy *= pc.params.z;
  return normalize(mat3(t * scale, b * scale, n) * m);
}

// How much of the sun reaches this point, with surface normal `n` and
// facing the sun by `nl`, 0 to 1.
float sunlight(vec3 n, float nl) {
  float d = dot(v_world - frame.eye.xyz, frame.view_dir.xyz);
  if (d > frame.cascade_ends.z) {
    return 1.0;
  }
  int c = d < frame.cascade_ends.x ? 0 : (d < frame.cascade_ends.y ? 1 : 2);
  // Looked up a little off the surface, along its normal, more so where
  // the sun grazes it, so a surface doesn't shadow itself. The offset is
  // a texel and a half of this cascade, whose size its scale gives.
  mat4 lvp = frame.light_vp[c];
  float texel_world = 2.0 / (float(textureSize(shadow_map, 0).y) * length(vec3(lvp[0][0], lvp[1][0], lvp[2][0])));
  vec3 lifted = v_world + n * texel_world * 1.5 * (1.0 - nl * 0.5);
  vec4 lp = lvp * vec4(lifted, 1.0);
  vec3 ndc = lp.xyz / lp.w;
  vec2 uv = vec2(ndc.x * 0.5 + 0.5, 0.5 - ndc.y * 0.5);
  float depth = ndc.z * 0.5 + 0.5;
  if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0 || depth > 1.0) {
    return 1.0;
  }
  vec2 size = vec2(textureSize(shadow_map, 0));
  vec2 texel = 1.0 / size;
  // Kept a texel inside this cascade's third of the atlas.
  uv.x = clamp((uv.x + float(c)) / 3.0, (float(c) + 0.0) / 3.0 + texel.x, (float(c) + 1.0) / 3.0 - texel.x);
  float lit = 0.0;
  for (int y = -1; y <= 1; y++) {
    for (int x = -1; x <= 1; x++) {
      lit += depth <= texture(shadow_map, uv + vec2(x, y) * texel).r ? 1.0 : 0.0;
    }
  }
  return lit / 9.0;
}

float ggx(float nh, float a) {
  float a2 = a * a;
  float d = nh * nh * (a2 - 1.0) + 1.0;
  return a2 / (PI * d * d);
}

float smith(float nv, float nl, float rough) {
  float k = (rough + 1.0) * (rough + 1.0) / 8.0;
  return nv / (nv * (1.0 - k) + k) * nl / (nl * (1.0 - k) + k);
}

vec3 aces(vec3 x) {
  return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}

vec3 to_srgb(vec3 c) {
  return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
}

void main() {
  vec4 base = texture(base_tex, v_uv) * pc.base;
  vec3 mr = texture(metal_rough_tex, v_uv).rgb;
  float metallic = clamp(pc.params.x * mr.b, 0.0, 1.0);
  float rough = clamp(pc.params.y * mr.g, 0.04, 1.0);
  vec3 n = normalize(v_normal);
  if (pc.params.w > 0.5) {
    n = mapped_normal(n);
  }
  vec3 v = normalize(frame.eye.xyz - v_world);
  vec3 l = normalize(-frame.light_dir.xyz);
  vec3 h = normalize(l + v);
  float nl = max(dot(n, l), 0.0);
  float nv = max(dot(n, v), 1e-4);
  float nh = max(dot(n, h), 0.0);
  float vh = max(dot(v, h), 0.0);
  vec3 f0 = mix(vec3(0.04), base.rgb, metallic);
  vec3 fresnel = f0 + (1.0 - f0) * pow(1.0 - vh, 5.0);
  vec3 specular = ggx(nh, rough * rough) * smith(nv, nl, rough) * fresnel / (4.0 * nv * max(nl, 1e-4));
  vec3 diffuse = (1.0 - fresnel) * (1.0 - metallic) * base.rgb / PI;
  vec3 direct = (diffuse + specular) * frame.light_color.rgb * nl * sunlight(normalize(v_normal), nl);
  // The sky above and its light bounced off the ground below.
  vec3 sky = mix(frame.ambient.rgb * 0.35, frame.ambient.rgb, n.y * 0.5 + 0.5);
  vec3 ambient_fresnel = f0 + (max(vec3(1.0 - rough), f0) - f0) * pow(1.0 - nv, 5.0);
  vec3 ambient = sky * ((1.0 - metallic) * base.rgb + ambient_fresnel * (1.0 - rough) * 0.5);
  vec3 emitted = texture(emissive_tex, v_uv).rgb * pc.emissive.rgb;
  frag = vec4(to_srgb(aces(direct + ambient + emitted)), base.a);
}
