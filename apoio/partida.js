// Contexto do roteiro e navegação independente dos resultados da busca.
const files=new Map(), byId=new Map(), scenes=new Map()
const scene=r=>r[11]?.[0].replace(/-\d+$/,'')||''
const kun=r=>/(?:[一-龯ァ-ヺー々]|>)君|(?:[一-龯ァ-ヺー々]|>)くん/u.test(r[3])&&!/-kun\b/i.test(r[5])
const ruby=r=>r[3].includes('<ruby')
function retoma(r){
 const pt=visible(r[5])
 return /\b(?:o tal|a tal|[nd]?aquel[ae]s?|[nd]?iss[oa]|aquilo|del[ae]s?|cuja?s?|cujos?|que (?:era|é) d[aeo]|(?:a|uma) coisa)\b/i.test(pt)||/あの|例の|あれ|それ|その|アレ|ソレ/.test(r[3])
}
function checkState(st,r){
 switch(st){
 case 'choices':return /SELECT/.test(r[11]?.[2]||'')
 case 'honor':return kun(r)
 case 'objects':return retoma(r)
 case 'ruby':return ruby(r)
 case 'flex':return r[12]
 default:return session.has(r[0])
 }
}
let board={},sheetUrl='',team={}
function inTab(d){return !$('batch').value||d.aba===$('batch').value}
function inArea(d){return !$('scope').value||d.area===$('scope').value}
function inTeam(path){
 const a=team[path],owner=$('owner').value,phase=$('phase').value
 if(owner&&(!a||owner!==a.pessoa))return false
 if(phase==='Livre')return a?.etapa==='Livre'&&!a.pessoa
 return !phase||a?.etapa===phase
}
function matchesGroup(r){
 const d=board[r[1]]
 return inTab(d)&&inArea(d)&&inTeam(r[1])&&(!$('fileFilter').value||$('fileFilter').value===r[1])&&(!$('sceneFilter').value||$('sceneFilter').value===scene(r))
}
function options(id,entries){
 const el=$(id)
 el.length=1
 for(const [value,label] of entries)el.add(new Option(label,value))
}
function areas(){
 const labels=[...new Set(Object.values(board).filter(inTab).map(d=>d.area))]
 options('scope',labels.map(s=>[s,s]))
 fileOptions()
}
function fileOptions(){
 const entries=Object.entries(board).filter(([path,d])=>inTab(d)&&inArea(d)&&inTeam(path))
 options('fileFilter',entries.map(([path,d])=>{
  const who=team[path]?.pessoa
  return [path,d.area+' · '+d.trecho+' ('+nf(d.entradas)+')'+(who?' · '+who:'')]
 }))
 sceneOptions()
}
function sceneOptions(){
 const f=$('fileFilter').value
 options('sceneFilter',[...(scenes.get(f)||[])].map(([s,n])=>[s,s+' · '+n]))
 $('sceneFilter').hidden=$('sceneFilter').length<2
}
function assignment(r){
 const path=r[1],d=board[path],a=team[path]
 const line=a?.linha||d.linha
 $('sheetLink').href=sheetUrl+'/edit#gid='+d.gid+'&range=B'+line+':J'+line
 $('sheetLink').textContent=d.aba+' / '+d.area+' / '+d.trecho+' ↗'
 const info=[nf(d.pt)+' de '+nf(d.entradas)+' em PT-BR']
 if(a){
  info.push(a.pessoa||'Sem responsável',a.etapa==='Livre'&&a.pessoa?'Etapa Livre com responsável · confirmar':a.etapa)
  if(a.informado!==d.pt)info.push('Planilha registra '+nf(a.informado))
  if(a.ultimo)info.push('Último ID '+a.ultimo)
 }
 $('work').textContent=info.join(' · ')
 $('note').textContent=a?[a.branch,a.nota].filter(Boolean).join(' · '):''
 const last=byId.get(a?.ultimo)
 $('jump').hidden=!last||last[1]!==path
 $('jump').onclick=()=>{if(last&&confirmMove())focusFile(last,false)}
}
async function refresh(){
 const btn=$('refresh')
 btn.disabled=true;$('sync').textContent='Consultando as quatro abas…'
 try{
  const response=await fetch('/equipe',{headers:H})
  if(!response.ok)throw Error()
  const incoming=await response.json()
  if(!Object.keys(board).every(path=>incoming[path]))throw Error()
  team=incoming
  const people=[...new Set(Object.values(team).map(a=>a.pessoa).filter(Boolean))].sort()
  const selected=$('owner').value
  options('owner',people.map(p=>[p,p]))
  if(people.includes(selected))$('owner').value=selected
  $('owner').disabled=$('phase').disabled=false
  const file=$('fileFilter').value,part=$('sceneFilter').value
  fileOptions()
  if([...$('fileFilter').options].some(opt=>opt.value===file)){
   $('fileFilter').value=file;sceneOptions();$('sceneFilter').value=part
  }
  if(cur)assignment(cur)
  if(selected||$('phase').value){
   const old=cur
   filter()
   if(old&&hits.includes(old)&&!dirty()&&!pending)show(old)
  }
  $('sync').textContent='Consultado às '+new Date().toLocaleTimeString('pt-BR')+' · somente leitura'
 }catch{
  $('sync').textContent='Falha ao atualizar. Confirme na planilha antes de reservar.'
 }finally{btn.disabled=false}
}
function prepare(){
 for(const r of data){
  byId.set(r[0],r)
  if(!files.has(r[1])){files.set(r[1],[]);scenes.set(r[1],new Map())}
  files.get(r[1]).push(r)
  const m=scenes.get(r[1]),s=scene(r)
  if(s)m.set(s,(m.get(s)||0)+1)
 }
 options('phase',['Livre','Em tradução','Em revisão','Em teste','PR pendente','Concluído','Bloqueado'].map(x=>[x,x]))
 areas()
 $('refresh').onclick=refresh
 $('batch').onchange=()=>{areas();filter()}
 $('owner').onchange=$('phase').onchange=()=>{fileOptions();filter()}
 $('scope').onchange=()=>{fileOptions();filter()}
 $('fileFilter').onchange=()=>{sceneOptions();filter()}
 $('sceneFilter').onchange=filter

 const id=document.cookie.match(/(?:^|; )recordMarker=([^;]+)/)?.[1]
 if(id)marker=byId.get(decodeURIComponent(id))
 syncMarker()
}
let marker
function syncMarker(){
 $('resume').disabled=!marker
 $('resume').title=marker?.[0]||'Use Marcar ponto na fala que deseja retomar'
}
function navigation(r){
 const arr=r?files.get(r[1]):[]
 $('position').textContent=r?r[2]+' / '+arr.length:'—'
 $('back').disabled=!r||r[2]<=1
 $('forward').disabled=!r||r[2]>=arr.length
 if(!r)return
 assignment(r)
 $('follow').textContent=scene(r)?'Seguir cena':'Seguir arquivo'
 $('pin').textContent=marker===r?'Marcado ✓':'Marcar ponto'
 const alerts=[]
 const box=$('neighbours')
 box.replaceChildren()
 for(let i=r[2]-3;i<=r[2]+1;i++){
  const other=arr[i]
  if(!other)continue
  const part=view.createElement('div'),label=view.createElement('small')
  label.textContent=(other===r?'Aqui · ':'')+other[0]+' · '+other[7]
  part.append(label)
  for(const t of [other[3],other[5]]){
   const line=view.createElement('p');line.textContent=visible(t)||'—';part.append(line)
  }
  if(other===r)part.className='here'
  box.append(part)
 }
 if($('state').value==='objects')$('continuity').open=true
 if(kun(r))alerts.push('Confira se 君 ou くん é tratamento ou pronome.')
 if(ruby(r))alerts.push('Ruby no JP. Confira a leitura e o sentido.')
 if(/マイルーム/.test(r[3])&&!r[5].includes('My Room'))alerts.push('My Room · conferir nome da função e possessivos.')
 if(/シンジ・ザ・ワールド/.test(r[3]))alerts.push('Conferir a piada e as respostas do Servo.')
 $('watch').textContent=alerts.join(' ')
}
function showSelected(r){
 clearTimeout(timer)
 $('workspace').classList.remove('searching')
 show(r)
}
function focusFile(r,onlyScene){
 clearTimeout(timer)
 $('owner').value=$('phase').value=$('state').value=$('q').value=''
 $('batch').value=board[r[1]].aba;areas();$('scope').value=board[r[1]].area
 fileOptions();$('fileFilter').value=r[1];sceneOptions()
 if(onlyScene)$('sceneFilter').value=scene(r)
 hits=files.get(r[1]).filter(matchesGroup)
 lim=Math.max(100,hits.indexOf(r)+1)
 showSelected(r)
 view.querySelector('.active')?.scrollIntoView({block:'nearest'})
}
function moveLine(d){
 const r=cur&&files.get(cur[1])[cur[2]-1+d]
 if(r&&confirmMove())focusFile(r,false)
}
$('back').onclick=()=>moveLine(-1)
$('forward').onclick=()=>moveLine(1)
$('follow').onclick=()=>{if(cur&&confirmMove())focusFile(cur,true)}
$('pin').onclick=()=>{
 marker=cur
 document.cookie='recordMarker='+encodeURIComponent(cur[0])+'; SameSite=Strict; Path=/; Max-Age=31536000'
 syncMarker();navigation(cur);msg('Ponto marcado neste navegador.')
}
$('resume').onclick=()=>{if(marker&&confirmMove())focusFile(marker,true)}
$('report').onclick=async()=>{
 const r=cur
 try{
  await view.defaultView.navigator.clipboard.writeText([r[0],r[1]+' #'+r[2],r[7],'JP '+r[3],'EN '+r[4],'PT-BR '+$('pt').value,$('measure').textContent,'Versão instalada / Servo / problema observado — '].join('\n'))
  msg('Relato copiado. Complete com a versão e o print.')
 }catch{msg('Permita copiar texto no navegador.',true)}
}
function compact(on){
 $('workspace').classList.toggle('playing',on)
 $('workspace').classList.remove('searching')
 $('compact').textContent=on?'Normal':'Em partida'
 if(cur)update()
}
$('compact').onclick=()=>compact(!$('workspace').classList.contains('playing'))
$('find').onclick=()=>{
 if($('workspace').classList.toggle('searching')){$('q').focus();$('q').select()}
 else if(cur)update()
}
if(matchMedia('(max-width:700px)').matches)compact(true)
if('documentPictureInPicture' in window){
 $('float').hidden=false
 $('float').onclick=async()=>{
  if(view!==document){view.defaultView.close();return}
  let win
  try{win=await window.documentPictureInPicture.requestWindow({width:480,height:830})}
  catch{alert('Janela flutuante indisponível. Use Em partida e encaixe o navegador ao lado do jogo.');return}
  const app=$('workspace'),wasCompact=app.classList.contains('playing')
  win.document.head.append(document.querySelector('style').cloneNode(true))
  win.document.documentElement.lang='pt-BR'
  win.document.documentElement.dataset.theme=document.documentElement.dataset.theme
  const note=document.createElement('p')
  note.textContent='Revisão aberta na janela flutuante. Feche-a para voltar.'
  document.body.append(note)
  win.document.body.append(app)
  view=win.document;view.addEventListener('keydown',keys)
  $('float').textContent='Voltar';$('compact').hidden=true;compact(true)
  win.addEventListener('pagehide',()=>{
   note.replaceWith(app);view=document
   $('float').textContent='Flutuar';$('compact').hidden=false;compact(wasCompact)
  },{once:true})
 }
}
