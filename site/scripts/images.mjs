// Lay the pipeline's output out as the site serves it, and list what is there.
// usage: node scripts/images.mjs SOURCE_DIR
// SOURCE_DIR is either the pipeline's output folder (8192x4096/clouds.jpg) or a download of
// the "latest" release (8192x4096-clouds.jpg). Both end up as public/images/8192x4096/clouds.jpg.
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const src = process.argv[2]
if (!src) { console.error('usage: node scripts/images.mjs SOURCE_DIR'); process.exit(2) }
const out = join(dirname(fileURLToPath(import.meta.url)), '../public/images')
rmSync(out, { recursive: true, force: true })

const CORE = ['clouds.jpg', 'clouds-alpha.png', 'earth.jpg']
const fail = (why) => { console.error(`${why}, not publishing`); process.exit(1) }

// The release keeps the files of layers that dropped out of the newest build, so only layers.json says what is current.
const list = existsSync(join(src, 'layers.json')) ? JSON.parse(readFileSync(join(src, 'layers.json'), 'utf8')) : {}
const layers = list.layers ?? []
const current = new Set([...CORE, ...(list.ground ? [list.ground.file] : []), ...layers.flatMap((l) => [l.alpha, l.earth])])

const files = {}
for (const rel of readdirSync(src, { recursive: true })) {
  const m = String(rel).match(/^(\d+x\d+)[-/\\]([\w-]+\.(?:jpg|png))$/)
  if (!m || !current.has(m[2])) continue
  mkdirSync(join(out, m[1]), { recursive: true })
  cpSync(join(src, rel), join(out, m[1], m[2]))
  ;(files[m[1]] ??= {})[m[2]] = statSync(join(src, rel)).size
}
for (const size of ['1024x512', '2048x1024', '4096x2048', '8192x4096'])
  for (const f of CORE) if (!files[size]?.[f]) fail(`missing ${size}/${f}`)
if (!existsSync(join(src, 'status.json'))) fail('missing status.json')
cpSync(join(src, 'status.json'), join(out, 'status.json'))

// never list a size that isn't there
for (const l of layers) l.sizes = l.sizes.filter((s) => files[s]?.[l.alpha] && files[s]?.[l.earth])
writeFileSync(join(out, 'layers.json'), JSON.stringify({ ...list, layers: layers.filter((l) => l.sizes.length) }, null, 1))
writeFileSync(join(out, 'files.json'), JSON.stringify(files, null, 1))
const total = Object.values(files).flatMap((f) => Object.values(f)).reduce((a, b) => a + b, 0)
console.log(`${layers.length} layers, ${Math.round(total / 1e6)} MB`)
if (total > 950e6) fail('GitHub Pages allows 1 GB per site')
