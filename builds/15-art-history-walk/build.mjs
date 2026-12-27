// node build.mjs [output] -> one HTML file
import { build } from 'esbuild'; import fs from 'fs'; const out = process.argv[2] || 'index.html';
const o = await build({ entryPoints: ['src/main.js'], bundle: true, minify: out === 'index.html', format: 'iife', write: false, legalComments: 'none', logLevel: 'warning' });
fs.writeFileSync(out, fs.readFileSync('src/index.html', 'utf8').replace('/*BUNDLE*/', () => o.outputFiles[0].text.replace(/<\/script/gi, '<\\/script'))); console.log(out, (o.outputFiles[0].text.length / 1024 | 0) + ' KB');
