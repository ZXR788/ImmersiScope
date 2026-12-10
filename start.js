'use strict';
// Static demonstration server. Node standard library only; no npm installation.
const http=require('http'),fs=require('fs'),path=require('path'),cp=require('child_process');
const args=process.argv.slice(2),pi=args.indexOf('--port');let port=pi>=0?Number(args[pi+1]):8080;
if(!Number.isInteger(port)||port<1024||port>65525){console.error('Choose a port between 1024 and 65525.');process.exit(1)}
const root=path.join(__dirname,'web'),mime={'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.csv':'text/csv; charset=utf-8','.png':'image/png','.jpg':'image/jpeg','.svg':'image/svg+xml','.ico':'image/x-icon'};
const server=http.createServer((req,res)=>{
 if(!['GET','HEAD'].includes(req.method)){res.writeHead(405);return res.end()}
 let decoded;try{decoded=decodeURIComponent(new URL(req.url,'http://localhost').pathname)}catch{res.writeHead(400);return res.end('Bad URL')}
 if(decoded.includes('\0')){res.writeHead(400);return res.end()}
 if(decoded==='/favicon.ico'){res.writeHead(204);return res.end()}
 const file=path.resolve(root,'.'+decoded+(decoded.endsWith('/')?'index.html':''));
 if(!file.startsWith(root+path.sep)){res.writeHead(403);return res.end('Forbidden')}
 fs.stat(file,(err,stat)=>{if(err||!stat.isFile()){res.writeHead(404);return res.end('Not found')}
 res.writeHead(200,{'Content-Type':mime[path.extname(file)]||'application/octet-stream','Content-Length':stat.size,'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});
 if(req.method==='HEAD')return res.end();const stream=fs.createReadStream(file);stream.on('error',()=>res.destroy());stream.pipe(res);
 });
});
let attempts=0;server.on('error',e=>{if(e.code==='EADDRINUSE'&&attempts++<10){port++;server.listen(port,'127.0.0.1')}else{console.error(e.message);process.exit(1)}});
server.on('listening',()=>{const url=`http://127.0.0.1:${port}/`;console.log(`\nImmersiScope\n${url}\nProject: ${__dirname}\nKeep this terminal open. Ctrl+C stops the server.\n`);
 if(!args.includes('--no-browser')){const command=process.platform==='darwin'?'open':process.platform==='win32'?'rundll32':'xdg-open';const openArgs=process.platform==='win32'?['url.dll,FileProtocolHandler',url]:[url];const child=cp.spawn(command,openArgs,{stdio:'ignore',detached:true});child.on('error',()=>console.log('Open the URL above in your browser.'));child.unref()}
});server.listen(port,'127.0.0.1');process.on('SIGINT',()=>server.close(()=>process.exit(0)));
