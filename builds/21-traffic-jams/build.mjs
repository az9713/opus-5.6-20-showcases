import { build } from 'esbuild'; import fs from 'fs'; const min = !process.argv.includes('--dev'), base = { bundle: true, minify: min, format: 'iife', write: false, legalComments: 'none', logLevel: 'warning', target: 'es2021' };
const w = (await build({ ...base, entryPoints: ['src/worker.js'] })).outputFiles[0].text; // the worker starts from a string, so that a double click on the file is enough
const js = (await build({ ...base, entryPoints: ['src/main.js'], define: { WORKER: JSON.stringify(w) }, loader: { '.json': 'text' } })).outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
fs.writeFileSync('index.html', fs.readFileSync('src/index.html', 'utf8').replace('/*BUNDLE*/', () => js)); console.log('index.html', (js.length / 1024 | 0) + ' KB');
