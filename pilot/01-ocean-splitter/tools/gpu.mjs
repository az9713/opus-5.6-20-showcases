import {createRequire} from 'module';
const r=createRequire('C:/Users/YOU/AppData/Roaming/npm/node_modules/playwright/package.json');
const {chromium}=r('playwright');
for (const headless of [true,false]) for (const args of [['--use-angle=d3d11','--force_high_performance_gpu'],['--use-angle=d3d11','--force_high_performance_gpu','--disable-gpu-vsync','--disable-frame-rate-limit']]){
 const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless,args});
 const p=await b.newPage();
 console.log(headless,args.length,await p.evaluate(async()=>{const g=document.createElement('canvas').getContext('webgl2',{powerPreference:'high-performance'});const e=g.getExtension('WEBGL_debug_renderer_info');let n=0;const t=performance.now();await new Promise(r=>{(function f(){n++;performance.now()-t<1000?requestAnimationFrame(f):r()})()});return [g.getParameter(e.UNMASKED_RENDERER_WEBGL),n,!!g.getExtension('EXT_color_buffer_float'),!!g.getExtension('EXT_disjoint_timer_query_webgl2'),g.getParameter(g.MAX_SAMPLES)].join(' | ')}));
 await b.close();}
