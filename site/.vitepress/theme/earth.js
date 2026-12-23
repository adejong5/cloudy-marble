// Draws an equirectangular map as a globe or a flat map with one WebGL2 shader.
const VERT = `#version 300 es
void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0, 1); }`

const FRAG = `#version 300 es
precision highp float;
uniform vec2 uRes, uCenter; uniform float uRadius; uniform vec2 uLook; uniform bool uFlat;
uniform sampler2D uBase, uOver; uniform float uOverKind;  // 0 none, 1 grey cloud map, 2 image with transparency
uniform float uSplit;                                     // left of this pixel the poles are mirrored, below 0 turns it off
uniform vec2 uReady;
out vec4 o;
const float PI = 3.14159265;
vec4 tex(sampler2D s, vec2 uv, vec2 dx, vec2 dy){ return textureGrad(s, uv, dx, dy); }
void main(){
  vec2 f = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y);
  vec2 p = (f - uCenter) / uRadius; p.y = -p.y;
  vec2 uv; float z = 1., r = length(p);
  if (uFlat) uv = vec2(uLook.x / (2. * PI) + .5 + p.x / 4., .5 - uLook.y / PI - p.y / 2.);
  else {
    vec2 q = r > 1. ? p / r : p; z = sqrt(max(0., 1. - dot(q, q)));
    float cl = cos(uLook.x), sl = sin(uLook.x), cp = cos(uLook.y), sp = sin(uLook.y);
    vec3 w = q.x * vec3(-sl, cl, 0) + q.y * vec3(-sp*cl, -sp*sl, cp) + z * vec3(cp*cl, cp*sl, sp);
    uv = vec2(atan(w.y, w.x) / (2. * PI) + .5, .5 - asin(clamp(w.z, -1., 1.)) / PI);
  }
  vec2 dx = dFdx(uv), dy = dFdy(uv);
  dx.x -= round(dx.x); dy.x -= round(dy.x);               // no seam where the map's two ends meet
  vec3 c = uReady.x > 0. ? tex(uBase, uv, dx, dy).rgb : vec3(.02, .03, .05);
  if (uOverKind > 0. && uReady.y > 0.) {
    vec2 m = uv; float lat = 90. - uv.y * 180.;
    if (f.x < uSplit && abs(lat) > 67.5) m.y = .5 - sign(lat) * (135. - abs(lat)) / 180.;
    vec4 t = tex(uOver, m, dx, dy);
    c = uOverKind < 1.5 ? mix(c, vec3(1), t.r) : c * (1. - t.a) + t.rgb;
  }
  if (uFlat) { o = vec4(uv.y < 0. || uv.y > 1. ? vec3(0) : c, 1); return; }
  c = mix(c * mix(.25, 1., smoothstep(0., .75, z)), vec3(.35, .6, 1.), .38 * pow(1. - z, 3.));
  float px = 1.5 / uRadius, inside = 1. - smoothstep(1. - px, 1., r);
  float halo = r > 1. ? .42 * exp(-(r - 1.) * 34.) : .42;
  o = vec4(mix(vec3(.3, .55, 1.) * halo, c, inside), 1);
}`

export const rad = (d) => d * Math.PI / 180

export function createEarth(canvas, { frame, onDraw } = {}) {
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'low-power' })
  if (!gl) return null
  const view = { lon: 0, lat: 0, zoom: 1, flat: false, split: -1 /* 0 to 1 */, spin: 0 }
  const tex = [null, null], kind = [0, 0], want = ['', '']
  let prog, U, raf = 0, last = 0, seen = true, dead = false, w = 0, h = 0, dpr = 1

  function setup() {
    prog = gl.createProgram()
    for (const [t, s] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]]) {
      const sh = gl.createShader(t); gl.shaderSource(sh, s); gl.compileShader(sh)
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS) && !gl.isContextLost()) console.error(gl.getShaderInfoLog(sh))
      gl.attachShader(prog, sh)
    }
    gl.linkProgram(prog); gl.useProgram(prog)
    U = new Proxy({}, { get: (c, k) => c[k] ??= gl.getUniformLocation(prog, k) })
    gl.uniform1i(U.uBase, 0); gl.uniform1i(U.uOver, 1)
  }
  setup()

  const maxSize = gl.getParameter(gl.MAX_TEXTURE_SIZE)
  const aniso = gl.getExtension('EXT_texture_filter_anisotropic')

  // Show each URL as it arrives, smallest first, so there is a globe on screen quickly.
  // Resolves to false if none of them could be loaded.
  async function load(unit, urls, k = 1) {
    const key = urls.join(); want[unit] = key
    let ok = false
    for (const u of urls) {
      const img = new Image(); img.src = u
      try { await img.decode() } catch { continue }
      if (dead || want[unit] !== key) return true
      if (img.naturalWidth > maxSize) continue
      const t = gl.createTexture()
      gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t)
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true)
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img)
      gl.generateMipmap(gl.TEXTURE_2D)
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
      if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8)
      if (tex[unit]) gl.deleteTexture(tex[unit])
      tex[unit] = t; kind[unit] = k; ok = true; draw()
    }
    return ok
  }
  function clear(unit) { want[unit] = ''; kind[unit] = 0; draw() }

  // centre and radius in CSS pixels; for the flat map the radius is half its height
  function place() {
    const f = frame ? frame(w, h, view) : { x: w / 2, y: h / 2, r: Math.min(w, h) * .46 }
    return { ...f, r: f.r * view.zoom }
  }

  function render(now) {
    raf = 0
    if (dead || !w) return
    const spin = view.spin && seen
    if (spin && last) view.lon += rad(view.spin) * Math.min(now - last, 100) / 1000
    last = spin ? now : 0
    const p = place()
    gl.viewport(0, 0, canvas.width, canvas.height)
    gl.uniform2f(U.uRes, canvas.width, canvas.height)
    gl.uniform2f(U.uCenter, p.x * dpr, p.y * dpr); gl.uniform1f(U.uRadius, p.r * dpr)
    gl.uniform2f(U.uLook, view.lon, view.lat); gl.uniform1i(U.uFlat, view.flat ? 1 : 0)
    gl.uniform1f(U.uSplit, view.split * canvas.width); gl.uniform1f(U.uOverKind, kind[1])
    gl.uniform2f(U.uReady, tex[0] ? 1 : 0, tex[1] ? 1 : 0)
    gl.drawArrays(gl.TRIANGLES, 0, 3)
    onDraw?.(view)
    if (spin) draw()
  }
  function draw() { if (!raf && !dead) raf = requestAnimationFrame(render) }

  const ro = new ResizeObserver(() => {
    w = canvas.clientWidth; h = canvas.clientHeight; dpr = Math.min(devicePixelRatio || 1, 2)
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr); draw()
  })
  ro.observe(canvas)
  const io = new IntersectionObserver(([e]) => { seen = e.isIntersecting; last = 0; if (seen) draw() })
  io.observe(canvas)

  return {
    view, draw, load, clear, place, maxSize,
    size: () => ({ w, h }),
    destroy() { dead = true; cancelAnimationFrame(raf); ro.disconnect(); io.disconnect(); gl.getExtension('WEBGL_lose_context')?.loseContext() }
  }
}

export const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches
