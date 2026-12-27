import { build } from 'esbuild'; import fs from 'fs';
const o = await build({ entryPoints: ['src/main.js'], bundle: true, minify: !process.argv.includes('--dev'), format: 'iife', write: false, legalComments: 'none', logLevel: 'warning' });
const js = o.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
fs.writeFileSync('index.html', fs.readFileSync('src/index.html', 'utf8').replace('/*BUNDLE*/', () => js)); console.log('index.html', (js.length / 1024 | 0) + ' KB');
