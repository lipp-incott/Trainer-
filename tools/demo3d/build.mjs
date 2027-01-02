// Bundles the upstream player, three.js and entry.ts into one script. Usage: npm ci && node build.mjs
import { build } from 'esbuild'
import { readFileSync } from 'node:fs'
const { snapshot } = JSON.parse(readFileSync(new URL('./candidates.json', import.meta.url), 'utf8'))
const out = new URL(`../../media/demo3d/${snapshot}/player.js`, import.meta.url).pathname
await build({
  entryPoints: [new URL('./entry.ts', import.meta.url).pathname],
  bundle: true, minify: true, format: 'iife', target: ['safari15', 'chrome100'], outfile: out, legalComments: 'none',
  banner: { js: '/* TalktoFit 3D Exercises player (MIT, (c) 2026 Mustafa Cihat Aykas) and three.js (MIT, (c) three.js authors). Licence texts: LICENSES.txt in this folder. Built by tools/demo3d/build.mjs, do not edit. */' },
})
console.log('built', out)
