// Captura autorizada pelo navegador. O vídeo nunca é enviado nem persistido.
let capture=null, cropArea=[0,.57,1,.43], drag=null, paused=false, installing=false
let readerTimer,epoch=0,lexicon,lexLang,lastKey='',lastSuggestion=''
function japaneseInto(box,source){
 box.replaceChildren()
 let end=0
 for(const m of source.matchAll(/<ruby=([^<>]+)>([^<>]+)<\/ruby>/gi)){
  const ruby=view.createElement('ruby'),rt=view.createElement('rt')
  rt.textContent=m[1];ruby.append(m[2],rt)
  box.append(source.slice(end,m.index),ruby)
  end=m.index+m[0].length
 }
 box.append(source.slice(end)||(!source?'Fonte JP indisponível neste computador':''))
 return end
}
function japanese(source){
 const end=japaneseInto($('jp'),source)
 $('rawJp').hidden=!end;$('rawJp').open=false
 $('jpTags').textContent=end?source:''
}
const screenVideo=document.createElement('video')
screenVideo.muted=true
const ocrText=t=>norm(t).replace(/[^\p{L}\p{N}]/gu,'')
const ocrMessage=t=>{
 const running=!!capture
 $('gameStrip').classList.toggle('running',running)
 $('gameStrip').classList.toggle('paused',paused)
 $('pauseRead').title=t
 $('ocrNotice').hidden=/^(Leitura desligada|Leitura pausada|Fala ·|Lendo…|Procurando fala|Leitura em espera|Edição em andamento)/.test(t)
 $('ocrState').textContent=t.startsWith('Conferir opções')?'Mais de uma fala possível · Ver opções':t
 $('crop').title='Área da fala · '+t
}
$('ocrState').onclick=()=>{if($('readerConfig').hidden)$('crop').click()}
const latinPath=/^Textos\//
function tokens(t,size){
 const result=new Set()
 for(let i=0;i+size<=t.length;i++)result.add(t.slice(i,i+size))
 return result
}
function dictionary(lang){
 if(lexicon&&lexLang===lang)return lexicon
 const size=lang==='ja'?2:3,parts=[],lookup=new Map()
 for(const r of data){
  if(!latinPath.test(r[1]))continue
  const strings=lang==='ja'?[r[3]]:[r[5],r[4],r[6]]
  const unique=new Set()
  for(const raw of strings.filter(Boolean).flatMap(variantes)){
   for(const page of raw.split(/<keywait>|<Voice=[^>]*>/i)){
    const t=ocrText(visible(page))
    if(t.length<size+2||unique.has(t))continue
    unique.add(t)
    const grams=tokens(t,size),i=parts.length
    parts.push({r,t,n:grams.size})
    for(const g of grams){
     if(!lookup.has(g))lookup.set(g,[])
     lookup.get(g).push(i)
    }
   }
  }
 }
 lexLang=lang
 return lexicon={parts,lookup,size}
}
function locate(text,lang){
 const dict=dictionary(lang),ranked=new Map(),min=lang==='ja'?6:12
 const lines=text.split('\n').map(ocrText).filter(Boolean).slice(-14)
 const samples=new Set([lines.join(''),...lines.slice(-5)])
 for(let n=2;n<=4&&n<lines.length;n++)samples.add(lines.slice(-n).join(''))
 const counts=new Uint16Array(dict.parts.length)
 for(const sample of samples){
  if(sample.length<min)continue
  const query=tokens(sample,dict.size),touched=[]
  for(const g of query){
   const found=dict.lookup.get(g)
   if(!found)continue
   for(const i of found)if(!counts[i]++)touched.push(i)
  }
  for(const i of touched){
   const part=dict.parts[i],common=counts[i]
   counts[i]=0
   if(common<Math.max(4,Math.min(query.size,part.n)*.42))continue
   const dice=2*common/(query.size+part.n)
   const coverage=common/query.size
   const full=common/part.n
   let score=Math.max(dice,coverage*.81+dice*.19,full*.74+dice*.26)
   if(part.t.length<min)score*=.55
   if(sample.length<min*1.5)score*=.90
   if(score<.50)continue
   const rec=ranked.get(part.r)
   if(!rec||rec.score<score)ranked.set(part.r,{r:part.r,score})
  }
 }
 return [...ranked.values()].sort((a,b)=>b.score-a.score).slice(0,40)
}
function acceptReading(text,lang){
 $('lastRead').textContent=text.slice(-350)||'Sem texto legível neste recorte.'
 const matches=text.trim()?desempatar(locate(text,lang)):[]
 const box=$('alternatives')
 box.replaceChildren()
 for(const m of matches.slice(0,5)){
  const b=view.createElement('button')
  b.textContent=m.r[0]+' · '+visible(m.r[5]||m.r[4]).slice(0,66)
  b.onclick=()=>{if(confirmMove()){focusFile(m.r,true);$('readerConfig').hidden=true}}
  box.append(b)
 }
 const best=matches[0]
 if(!best){lastSuggestion='';ocrMessage('Procurando fala…');return}
 const key=best.r[0]
 if(best.score<.70||matches[1]&&best.score-matches[1].score<.065){
  lastSuggestion=''
  ocrMessage('Conferir opções em Área da fala')
  return
 }
 if(dirty()||pending||installing){lastSuggestion='';ocrMessage('Edição em andamento · leitura em espera');return}
 if(currentTab!=='dialogue'||$('routePrefs').open||!$('toolsMenu').hidden){lastSuggestion='';return}
 if(!$('autoFollow').checked||!$('readerConfig').hidden||!$('patchBox').hidden||!$('sendBox').hidden||(view.hasFocus()&&(view.activeElement===$('pt')||view.activeElement===$('q')))||$('workspace').classList.contains('searching')){
  ocrMessage('Sugestão · '+key)
  return
 }
 // Exige duas amostras seguidas para evitar saltos durante a animação das letras.
 if(lastSuggestion===key){
  if(lastKey!==key&&best.r!==cur)focusFile(best.r,true)
  lastKey=key
  ocrMessage('Fala · '+key)
 }else{lastSuggestion=key;ocrMessage('Lendo…')}
}
function renderCrop(){
 if(!capture||!screenVideo.videoWidth)return
 const c=$('cropCanvas'),ctx=c.getContext('2d')
 c.hidden=false;c.width=720;c.height=Math.round(720*screenVideo.videoHeight/screenVideo.videoWidth)
 ctx.drawImage(screenVideo,0,0,c.width,c.height)
 const [x,y,w,h]=cropArea
 ctx.strokeStyle='#fff659';ctx.lineWidth=4
 ctx.strokeRect(x*c.width,y*c.height,w*c.width,h*c.height)
}
function relativePoint(e){
 const rect=$('cropCanvas').getBoundingClientRect(),unit=v=>Math.min(1,Math.max(0,v))
 return [unit((e.clientX-rect.left)/rect.width),unit((e.clientY-rect.top)/rect.height)]
}
$('cropCanvas').onpointerdown=e=>{
 drag=relativePoint(e);e.currentTarget.setPointerCapture(e.pointerId)
}
$('cropCanvas').onpointermove=e=>{
 if(!drag)return
 const [x,y]=relativePoint(e),[a,b]=drag
 if(Math.abs(x-a)<.05||Math.abs(y-b)<.03)return
 cropArea=[Math.min(x,a),Math.min(y,b),Math.abs(x-a),Math.abs(y-b)]
 $('region').value='custom';renderCrop()
}
$('cropCanvas').onpointerup=$('cropCanvas').onpointercancel=()=>{drag=null;lastKey=lastSuggestion=''}
$('region').onchange=()=>{
 cropArea=$('region').value==='full'?[0,0,1,1]:[0,.57,1,.43]
 lastKey=lastSuggestion='';renderCrop()
}
$('language').onchange=()=>{lexicon=null;lastKey=lastSuggestion=''}
$('crop').onclick=()=>{$('sendBox').hidden=true;$('readerConfig').hidden=!$('readerConfig').hidden;$('patchBox').hidden=true;renderCrop()}
$('doneCrop').onclick=()=>{$('readerConfig').hidden=true;lastKey=lastSuggestion=''}
function stopReading(message='Leitura desligada'){
 epoch++;clearTimeout(readerTimer)
 if(capture)for(const track of capture.getTracks())track.stop()
 capture=null;screenVideo.srcObject=null;paused=false;drag=null
 $('cropCanvas').width=1;$('cropCanvas').hidden=true
 $('lastRead').textContent='';$('alternatives').replaceChildren()
 $('pauseRead').hidden=true;$('readScreen').textContent='Ler falas';$('readScreen').title='Compartilhar a janela do jogo'
 lastKey=lastSuggestion='';ocrMessage(message)
}
function frame(source,area){
 const w=source.videoWidth||source.width,h=source.videoHeight||source.height
 const [x,y,dx,dy]=area,scale=Math.min(2,1920/(w*dx),1400/(h*dy))
 const canvas=document.createElement('canvas')
 canvas.width=Math.round(w*dx*scale);canvas.height=Math.round(h*dy*scale)
 const ctx=canvas.getContext('2d')
 ctx.filter='grayscale(100%) contrast(145%)'
 ctx.drawImage(source,x*w,y*h,w*dx,h*dy,0,0,canvas.width,canvas.height)
 return new Promise(resolve=>canvas.toBlob(resolve,'image/png'))
}
async function readImage(source,area,lang){
 const blob=await frame(source,area)
 if(!blob)throw Error('Recorte indisponível.')
 const res=await fetch('/ocr/'+lang,{method:'POST',headers:H,body:blob})
 const obj=await res.json()
 if(!res.ok)throw Error(obj.erro||'Erro do leitor local.')
 return obj.texto
}
async function readLoop(id){
 if(id!==epoch||!capture)return
 if(!paused&&!dirty()&&!pending&&!installing&&!drag&&screenVideo.readyState>=2){
  try{
   const lang=$('language').value,area=cropArea
   const text=await readImage(screenVideo,area,lang)
   if(id!==epoch)return
   if(!paused&&lang===$('language').value&&area===cropArea){
    if(!$('readerConfig').hidden)renderCrop()
    acceptReading(text,lang)
   }
  }catch(err){if(id===epoch)stopReading(err.message);return}
 }else if(dirty()&&!paused)ocrMessage('Leitura em espera · salve a edição')
 if(id===epoch)readerTimer=setTimeout(()=>readLoop(id),640)
}
$('readScreen').onclick=async()=>{
 if(capture){stopReading();return}
 const media=view.defaultView.navigator.mediaDevices
 if(!media?.getDisplayMedia){ocrMessage('Abra o painel no Chrome ou Edge.');return}
 try{
  capture=await media.getDisplayMedia({video:{displaySurface:'window',frameRate:{ideal:4}},audio:false,selfBrowserSurface:'exclude'})
  capture.getVideoTracks()[0].onended=()=>stopReading()
  screenVideo.srcObject=capture;await screenVideo.play()
  $('readScreen').textContent='Parar';$('readScreen').title='Encerrar leitura';$('pauseRead').hidden=false;$('pauseRead').textContent='Pausar'
  ocrMessage('Procurando fala…');renderCrop();readLoop(++epoch)
 }catch{stopReading('Captura não iniciada. Selecione a janela da demo.')}
}
$('pauseRead').onclick=()=>{
 paused=!paused;lastKey=lastSuggestion=''
 $('pauseRead').textContent=paused?'Continuar':'Pausar'
 ocrMessage(paused?'Leitura pausada':'Procurando fala…')
}
window.addEventListener('pagehide',()=>stopReading())
function ocuparPainel(ocupado){
 installing=ocupado
 $('workspace').inert=ocupado
}
$('package').onclick=async()=>{
 if(installing)return
 $('sendBox').hidden=true
 $('readerConfig').hidden=true;$('patchBox').hidden=!$('patchBox').hidden
 if(!$('gameFolder').value&&!$('patchBox').hidden){
  try{
   const res=await fetch('/pasta',{headers:H})
   const result=await res.json()
   if(!$('gameFolder').value)$('gameFolder').value=result.pasta
  }catch{$('installState').textContent='Informe a pasta da demo.'}
 }
}
$('closePatch').onclick=()=>{$('patchBox').hidden=true}
async function runPatch(action){
 const status=$('installState')
 if(installing)return
 if(dirty()||pending){status.textContent='Salve a edição antes de prosseguir.';return}
 const folder=$('gameFolder').value.trim()
 if(!folder){status.textContent='Indique a pasta que contém Record.exe.';return}
 if(!view.defaultView.confirm((action==='instalar'?'Recompilar e instalar para teste':'Desfazer a última instalação do painel')+' em '+folder+'?'))return
 if(capture)stopReading()
 ocuparPainel(true)
 $('install').disabled=$('undoInstall').disabled=$('gameFolder').disabled=true
 status.textContent='Aguarde a verificação do pacote…'
 try{
  const res=await fetch('/'+action,{method:'POST',headers:{...H,'Content-Type':'application/json'},body:JSON.stringify({pasta:folder})})
  const obj=await res.json()
  status.textContent=res.ok?obj.texto:obj.erro
  if(res.ok&&obj.refs){
   const instalado=Object.keys(obj.refs).length>0
   for(const r of data)if(latinPath.test(r[1])){
    r[6]=obj.refs[r[0]]||''
    if(r[14])Object.assign(r[14],{instalado,interfaceRubis:!!obj.interfaceRubis})
   }
   lexicon=null;if(cur)$('toggle').disabled=cur[6]===null;list();update()
  }
 }catch{status.textContent='Sem resposta. Confira o terminal e o arquivo antes de repetir.'}
 finally{ocuparPainel(false);$('install').disabled=$('undoInstall').disabled=$('gameFolder').disabled=false}
}
$('install').onclick=()=>runPatch('instalar')
$('undoInstall').onclick=()=>runPatch('restaurar')

let preview
$('updateMain').onclick=async()=>{
 if(installing)return
 const state=$('sendState')
 $('gitTitle').textContent='Atualizar com a main'
 $('patchBox').hidden=$('readerConfig').hidden=$('sendDetails').hidden=true
 $('sendBox').hidden=false
 preview=null
 if(dirty()||pending){state.textContent='Salve a fala antes de atualizar.';return}
 if(!view.defaultView.confirm('Trazer a main para a branch atual? Nenhuma revisão será publicada. Se houver novidades, o painel vai reiniciar.')){$('sendBox').hidden=true;return}
 ocuparPainel(true)
 $('closeSend').disabled=true
 state.textContent='Consultando a main no GitHub…'
 let mudou=false
 try{
  const res=await fetch('/atualizar',{method:'POST',headers:{...H,'Content-Type':'application/json'},body:'{}'})
  const result=await res.json()
  if(!res.ok){state.textContent=result.erro;return}
  mudou=result.mudou
  if(!mudou){state.textContent=result.branch+' já inclui a main.';return}
  window.onbeforeunload=null
  const message=result.reiniciar?'O painel vai reabrir. Pode fechar esta aba.':'Feche esta aba e abra Abrir painel.cmd novamente.'
  if(capture)stopReading()
  $('closeSend').hidden=true
  $('sendBox').hidden=false
  state.textContent=result.branch+' atualizada com a main ('+result.commit+'). '+message
 }catch{state.textContent='Sem resposta. Reinicie o painel e confira a branch no VS Code.'}
 finally{
  if(!mudou){ocuparPainel(false);$('closeSend').disabled=false}
 }
}
async function gitStep(send){
 if(installing)return
 $('gitTitle').textContent='Enviar revisão · GitHub'
 const state=$('sendState'),branch=$('branchName')
 $('patchBox').hidden=$('readerConfig').hidden=true
 $('sendBox').hidden=false
 if(dirty()||pending){state.textContent='Salve sua edição e clique em Enviar novamente.';$('sendDetails').hidden=true;return}
 if(send&&(!preview||!view.defaultView.confirm('Publicar a revisão em '+branch.value+' no GitHub?')))return
 ocuparPainel(true)
 $('sendDetails').hidden=true
 state.textContent=send?'Publicando a revisão…':'Conferindo os arquivos…'
 try{
  const obj=send?{branch:branch.value,assinatura:preview.assinatura}:{}
  const res=await fetch(send?'/publicar':'/conferir',{method:'POST',headers:{...H,'Content-Type':'application/json'},body:JSON.stringify(obj)})
  const result=await res.json()
  if(!res.ok){state.textContent=result.erro;return}
  if(send){
   const a=view.createElement('a')
   a.href=result.link;a.textContent=result.link;a.target='_blank';a.rel='noopener noreferrer'
   state.textContent='Publicado · '+result.commit+'. Mande este link ao Thiago. '
   state.append(a)
   if(result.restantes?.length)state.append(' Ainda há edições locais. Confira e envie quando terminar.')
   preview=null
  }else{
   preview=result
   state.textContent=result.branch==='main'?'Troque “minha-revisao” pelo seu apelido e trecho. O painel cria a branch para você.':'O painel vai usar a sua branch atual.'
   if(result.reenvio){
    state.textContent='Retomando o envio do commit salvo. Suas outras edições ficam no computador.'
   }else if(result.preparados?.length){
    state.textContent+=' Inclui os arquivos preparados no VS Code e os commits pendentes.'
    if(result.restantes.length)state.textContent+=' Ficam no computador as edições ainda não preparadas em '+result.restantes.join(', ')+'.'
   }
   branch.value=result.sugestao;branch.disabled=result.branch!=='main'
   $('gitFiles').replaceChildren(...result.arquivos.map(path=>{
    const li=view.createElement('li')
    li.textContent=path+(result.preparados?.includes(path)?' · preparado':result.restantes?.includes(path)?' · só o commit anterior':result.novos.includes(path)?' · edição local':' · commit pendente');return li
   }))
   $('sendDetails').hidden=false
  }
 }catch{state.textContent='Sem resposta. Verifique a branch no VS Code antes de repetir.'}
 finally{ocuparPainel(false)}
}
$('sendReview').onclick=()=>gitStep(false)
$('publish').onclick=()=>gitStep(true)
$('closeSend').onclick=()=>{$('sendBox').hidden=true}
