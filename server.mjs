import http from 'node:http';
import {games} from './dist/catalog.js';
import {readFile} from 'node:fs/promises';
const files={'/':'index.html','/index.html':'index.html','/app.js':'app.js','/model.js':'model.js','/catalog.js':'catalog.js','/style.css':'style.css'};
for(const game of games)files[`/${game.image.src}`]=game.image.src;
for(const name of ['devices','device-gamepad-2','stack-2','circle-check','scale','chevron-down'])files[`/assets/icons/${name}.svg`]=`assets/icons/${name}.svg`;
files['/assets/stardew-valley.jpg']='assets/stardew-valley.jpg';
http.createServer(async(req,res)=>{const path=files[new URL(req.url,'http://localhost').pathname];if(!path){res.writeHead(404);res.end('Not found');return;}try{const data=await readFile(new URL(`./dist/${path}`,import.meta.url));res.setHeader('Content-Type',path.endsWith('.jpg')?'image/jpeg':path.endsWith('.png')?'image/png':path.endsWith('.svg')?'image/svg+xml':path.endsWith('.js')?'text/javascript; charset=utf-8':path.endsWith('.css')?'text/css; charset=utf-8':'text/html; charset=utf-8');res.end(data);}catch{res.writeHead(500);res.end('Unable to load page');}}).listen(4173,'127.0.0.1',()=>console.log('Local: http://127.0.0.1:4173'));
