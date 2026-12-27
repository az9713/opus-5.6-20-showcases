import { build } from 'esbuild'; import fs from 'fs';
const o = await build({ entryPoints: ['src/main.js'], bundle: true, minify: !process.argv.includes('--dev'), format: 'iife', write: false, legalComments: 'none', logLevel: 'warning' });
const js = o.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
const b64 = f => fs.readFileSync(f).toString('base64');
const css = fs.readFileSync('src/style.css', 'utf8').replace(/FONT\((\w+)\)/g, (_, f) => `url(data:font/woff2;base64,${b64('src/' + f + '.woff2')}) format('woff2')`);
const h = fs.readFileSync('src/index.html', 'utf8').replace('/*CSS*/', () => css).replace('/*BUNDLE*/', () => js);
fs.writeFileSync('index.html', h); console.log('index.html', (h.length / 1024 | 0) + ' KB');
