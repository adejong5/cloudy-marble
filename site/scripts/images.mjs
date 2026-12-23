// Lay the pipeline's output out as the site serves it, and list what is there.
// usage: node scripts/images.mjs SOURCE_DIR
// SOURCE_DIR is either the pipeline's output folder (8192x4096/clouds.jpg) or a download of
// the "latest" release (8192x4096-clouds.jpg). Both end up as public/images/8192x4096/clouds.jpg.
import { cpSync, existsSync, mkdirSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const src = process.argv[2]
if (!src) { console.error('usage: node scripts/images.mjs SOURCE_DIR'); process.exit(2) }
const out = join(dirname(fileURLToPath(import.meta.url)), '../public/images')
rmSync(out, { recursive: true, force: true })

const files = {}
for (const rel of readdirSync(src, { recursive: true })) {
  const m = String(rel).match(/^(\d+x\d+)[-/\\]([\w-]+\.(?:jpg|png))$/)
  if (!m) continue
  mkdirSync(join(out, m[1]), { recursive: true })
  cpSync(join(src, rel), join(out, m[1], m[2]))
  ;(files[m[1]] ??= {})[m[2]] = statSync(join(src, rel)).size
}
for (const need of ['1024x512', '2048x1024', '4096x2048', '8192x4096'])
  for (const f of ['clouds.jpg', 'clouds-alpha.png', 'earth.jpg'])
    if (!files[need]?.[f]) { console.error(`missing ${need}/${f}, not publishing`); process.exit(1) }
if (!existsSync(join(src, 'status.json'))) { console.error('missing status.json, not publishing'); process.exit(1) }
cpSync(join(src, 'status.json'), join(out, 'status.json'))
// layers.json lists anything beyond clouds; an empty list means there is nothing more yet
if (existsSync(join(src, 'layers.json'))) cpSync(join(src, 'layers.json'), join(out, 'layers.json'))
else writeFileSync(join(out, 'layers.json'), '[]')
writeFileSync(join(out, 'files.json'), JSON.stringify(files, null, 1))
console.log(Object.entries(files).map(([s, f]) => `${s}: ${Object.keys(f).join(', ')}`).join('\n'))
