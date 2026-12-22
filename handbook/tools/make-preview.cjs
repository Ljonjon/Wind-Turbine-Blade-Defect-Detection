const fs=require('fs'),{marked}=require('marked'),assert=require('assert')
const path=require("node:path")
const dir=process.argv[2],dest=process.argv[3]
if(!dir||!dest)throw Error("Usage: node make-preview.cjs HANDBOOK NEW_FILE.html")
const groups=require('./nav.json')
const names=Object.assign({},...groups.map(x=>x[1])),sections=[]
const enc=x=>x.replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;').replaceAll('>','&gt;')
function embed(_,key,path){
 const file=fs.readFileSync(dir+'/public/'+path)
 const ext=path.split('.').pop()
 if(ext==='html')return 'srcdoc="'+enc(file.toString())+'"'
 let mime={png:'image/png',mp4:'video/mp4',srt:'application/x-subrip'}[ext];assert(mime)
 return key+'="data:'+mime+';base64,'+file.toString('base64')+'"'+(ext==='srt'?' download="'+path.split('/').pop()+'"':'')
}
let nav=''
for(const [type,pages] of groups){
 nav+='<strong>'+type+'</strong>'
 for(const [id,title] of Object.entries(pages)){
 nav+='<a href="#'+id+'">'+title+'</a>'
 let text=fs.readFileSync(dir+'/'+id+'.md','utf8')
 let body=marked(text).replace(/href="\.\/([-\w]+)"/g,(_,x)=>{assert(names[x],x);return 'href="#'+x+'"'}).replace(/(src|href)="\/([^"]+)"/g,embed)
 let i=0
 body=body.replace(/<h2>/g,()=>'<h2 id="'+id+'-'+(++i)+'">')
 sections.push('<article id="'+id+'" '+(id==='index'?'':'hidden')+'><div class="crumb">'+type+'　/　'+title+'</div>'+body+'</article>')
 }}
let out=fs.readFileSync(path.join(__dirname,'book-shell.html'),'utf8').replace('NAVIGATION',()=>nav).replace('CONTENT',()=>sections.join('\n'))
fs.writeFileSync(dest,out,{flag:'wx'})
console.log(sections.length,out.length)
