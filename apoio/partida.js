// Controles vetoriais locais, inclusive na janela flutuante.
const icons={
 sync:'M20 11a8 8 0 0 0-14-4L3 10m0-6v6h6M4 13a8 8 0 0 0 14 4l3-3m0 6v-6h-6',
 search:'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0m-2 5 6 6',
 close:'M5 5l14 14M19 5 5 19',
 crop:'M3 9V4h5m8 0h5v5m0 6v5h-5m-8 0H3v-5m4-4h10m-10 4h6',
 float:'M9 19H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h16a1 1 0 0 1 1 1v3m-8 3h8v7h-8z',
 more:'M4 12a1 1 0 1 0 2 0 1 1 0 1 0-2 0m7 0a1 1 0 1 0 2 0 1 1 0 1 0-2 0m7 0a1 1 0 1 0 2 0 1 1 0 1 0-2 0',
 pin:'M6 4q0-1 1-1h10q1 0 1 1v17l-6-4-6 4z',
 resume:'M4 5v5h5M4 10a8 8 0 1 1 1 7m7-10v5l3 2',
 package:'M3 7l9-5 9 5v10l-9 5-9-5zM3 7l9 5 9-5m-9 5v10M8 4l9 5',
 send:'M3 10 21 3l-7 18-3-8-8-3zm8 3L21 3',
 compact:'M4 3v18M20 3v18M8 7h8M8 12h8M8 17h8',
 filters:'M3 6h4m4 0h10M3 17h10m4 0h4M7 4h4v4H7zM13 15h4v4h-4z',
 back:'M15 5l-7 7 7 7',forward:'M9 5l7 7-7 7',
 undo:'M9 5 3 11l6 6m-6-6h12q6 0 6 7',
 dialogue:'M6 4h12q3 0 3 3v8q0 3-3 3H9l-5 3v-4q-1-1-1-3V7q0-3 3-3zm2 5h8m-8 4h5',
 context:'M4 5q4-2 8 1 4-3 8-1v14q-4-2-8 1-4-3-8-1zM12 6v14',
 preview:'M2 12Q12 -4 22 12 12 28 2 12ZM15 12a3 3 0 1 0-6 0 3 3 0 1 0 6 0',
 info:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 11v5m0-9v.5',
 compare:'M3 3h7v18H3zm11 0h7v18h-7z',
 save:'M4 4h12l4 4v12H4zm4 0v6h7V4M8 20v-6h8v6'
}
function icon(btn,key,label){
 let svg=btn.querySelector('svg')
 if(!svg){
  svg=document.createElementNS('http://www.w3.org/2000/svg','svg')
  svg.setAttribute('viewBox','0 0 24 24')
  svg.setAttribute('aria-hidden','true')
  svg.append(document.createElementNS(svg.namespaceURI,'path'));btn.prepend(svg)
 }
 svg.firstChild.setAttribute('d',icons[key])
 if(label){btn.title=label;btn.setAttribute('aria-label',label)}
}
for(const b of view.querySelectorAll('[data-icon]'))icon(b,b.dataset.icon,b.title)
let currentTab='dialogue'
function resetScroll(){
 $('pane').scrollTop=0
 if(currentTab==='continuity'){
  const here=$('neighbours').querySelector('.here')
  if(here)$('pane').scrollTop=here.offsetTop-32
 }
}
function tab(id){
 currentTab=id
 const slot=$(id==='sim'?'fullPreview':'inlinePreview')
 if($('preview').parentNode!==slot)slot.append($('preview'))
 for(const button of $('views').children){
  const active=button.dataset.show===id
  $(button.dataset.show).hidden=!active
  button.setAttribute('aria-pressed',active)
 }
 if(cur)update()
 resetScroll()
}
for(const button of $('views').children)button.onclick=()=>tab(button.dataset.show)
$('level').onclick=()=>tab('sim')
function toggleMenu(open){
 $('toolsMenu').hidden=!open
 $('moreTools').setAttribute('aria-expanded',open)
}
function dismiss(){
 toggleMenu(false)
 for(const id of ['readerConfig','patchBox','sendBox'])$(id).hidden=true
}
$('moreTools').onclick=()=>{const open=$('toolsMenu').hidden;dismiss();toggleMenu(open)}
$('workspace').addEventListener('pointerdown',e=>{
 if(!e.target.closest('#toolsMenu,#moreTools'))toggleMenu(false)
})
$('toolsMenu').addEventListener('click',e=>{if(e.target.closest('button'))toggleMenu(false)})
$('filters').onclick=()=>{
 $('filterBody').hidden=!$('filterBody').hidden
 $('filters').setAttribute('aria-expanded',!$('filterBody').hidden)
}
// Recalcula o texto também ao ancorar a janela ou mudar o zoom.
let sourceMode=''
function sizeWindow(){
 const h=$('workspace').clientHeight
 const mode=h<465?'short':h<=620?'medium':'full'
 if(mode!==sourceMode){
  sourceMode=mode
  $('japanese').open=mode!=='short'
  $('english').open=mode==='full'
 }
 fitEditor()
}
const watcher=new ResizeObserver(sizeWindow)
watcher.observe($('workspace'))
watcher.observe($('pane'))
const names=new Map()
function actor(r){
 const name=r[11]?.[3]
 return byId.get(r[11]?.[4])?.[5]||byId.get(names.get(name))?.[5]||(!name||['None','TALKER','base'].includes(name)?'':name)
}
function labelScene(r,numero,total){
 const a=board[r[1]]
 $('chapter').textContent=a.area
 $('sectionName').textContent=a.trecho
 $('speaker').textContent=actor(r)
 $('track').firstElementChild.style.width=(100*numero/total)+'%'
 $('pin').setAttribute('aria-pressed',marker===r)
 icon($('pin'),'pin',marker===r?'Ponto marcado':'Marcar ponto')
}
function linePreview(other,r){
 const part=view.createElement('article'),label=view.createElement('button')
 label.textContent=[other===r?'Fala atual':emSequencia(r)?board[other[1]].trecho+' '+other[2]:other[2],actor(other)].filter(Boolean).join('  ·  ')
 label.title=other[0]
 label.onclick=()=>{if(other===cur)tab('dialogue');else if(confirmMove())focusFile(other,false)}
 part.append(label)
 const text=view.createElement('p')
 text.textContent=visible(other[5]||other[4]||other[3])||'—'
 part.append(text)
 if(other[3]){
  const details=view.createElement('details'),summary=view.createElement('summary'),jp=view.createElement('p')
  summary.textContent='JP';jp.lang='ja';japaneseInto(jp,other[3])
  details.append(summary,jp);part.append(details)
 }
 if(other===r)part.className='here'
 return part
}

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
 case 'rubypt':return r[5].includes('<ruby=')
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
  if(r[0].startsWith('CHARA_NAME_')&&r[3]&&r[5])names.set(r[3],r[0])
  if(!files.has(r[1])){files.set(r[1],[]);scenes.set(r[1],new Map())}
  files.get(r[1]).push(r)
  const m=scenes.get(r[1]),s=scene(r)
  if(s)m.set(s,(m.get(s)||0)+1)
 }
 $('batch').value=''
 options('phase',['Livre','Em tradução','Em revisão','Em teste','PR pendente','Concluído','Bloqueado'].map(x=>[x,x]))
 areas()
 $('refresh').onclick=()=>{
  $('filterBody').hidden=false
  $('filters').setAttribute('aria-expanded',true)
  refresh()
 }
 for(const id of ['batch','scope','owner','phase','state','fileFilter','sceneFilter'])
  $(id).addEventListener('change',()=>{focoAutomatico=false})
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
 const seq=emSequencia(r)&&trajeto(r)
 const arr=seq?seq.linhas:r?files.get(r[1]):[],pos=seq?seq.pos:r?r[2]-1:0
 const numero=seq?pos-seq.ini+1:pos+1,total=seq?seq.fim-seq.ini:arr.length
 $('position').textContent=r?numero+' / '+total:'—'
 $('back').disabled=!r||pos<1
 $('forward').disabled=!r||pos>=arr.length-1
 icon($('back'),'back',seq?'Fala anterior da história':'Linha anterior do arquivo')
 icon($('forward'),'forward',seq?'Próxima fala da história':'Próxima linha do arquivo')
 if(!r)return
 mostrarHistoria(r)
 assignment(r)
 $('follow').textContent=scene(r)?'Seguir cena':'Seguir arquivo'
 labelScene(r,numero,total)
 const alerts=[]
 const box=$('neighbours')
 box.replaceChildren()
 for(const other of arr.slice(Math.max(0,pos-2),pos+3))box.append(linePreview(other,r))
 if(kun(r))alerts.push('Confira se 君 ou くん é tratamento ou pronome.')
 if(ruby(r))alerts.push('Ruby no JP. Confira a leitura e o sentido.')
 if(/マイルーム/.test(r[3])&&!r[5].includes('My Room'))alerts.push('My Room · conferir nome da função e possessivos.')
 if(/シンジ・ザ・ワールド/.test(r[3]))alerts.push('Conferir a piada e as respostas do Servo.')
 $('watch').textContent=alerts.join(' ')
}
function showSelected(r){
 clearTimeout(timer)
 $('workspace').classList.remove('searching')
 tab('dialogue');show(r)
}
// A leitura da tela e a navegação limitam os resultados à cena temporariamente.
let focoAutomatico=false
function buscaAmpla(){
 focoAutomatico=false
 $('batch').value=$('owner').value=$('phase').value=$('state').value=''
 areas()
}
function focusFile(r,onlyScene){
 if(emSequencia(r))return seguirHistoria(r)
 clearTimeout(timer)
 focoAutomatico=true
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
 const seq=emSequencia(cur)&&trajeto(cur)
 const r=seq?seq.linhas[seq.pos+d]:cur&&files.get(cur[1])[cur[2]-1+d]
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
 $('compact').lastElementChild.textContent=on?'Modo completo':'Em partida'
 syncSearch()
 if(cur)update()
}
$('compact').onclick=()=>compact(!$('workspace').classList.contains('playing'))
function syncSearch(){
 const active=$('workspace').classList.contains('searching')
 icon($('find'),active?'close':'search',active?'Voltar à fala':'Buscar')
}
new MutationObserver(syncSearch).observe($('workspace'),{attributes:true,attributeFilter:['class']})
$('find').onclick=()=>{
 dismiss()
 if($('workspace').classList.toggle('searching')){$('q').focus();$('q').select()}
 else if(cur)update()
}
const narrow=matchMedia('(max-width:820px)')
if(narrow.matches)compact(true)
narrow.onchange=()=>{if(view===document)compact(narrow.matches)}

if('documentPictureInPicture' in window){
 $('float').hidden=false
 $('float').onclick=async()=>{
  dismiss()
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
  view=win.document;view.addEventListener('keydown',keys);sizeWindow()
  $('float').lastElementChild.textContent='Voltar';icon($('float'),'float','Voltar à janela principal');$('compact').hidden=true;compact(true)
  win.addEventListener('pagehide',()=>{
   note.replaceWith(app);view=document;sizeWindow()
   $('float').lastElementChild.textContent='Flutuar';icon($('float'),'float','Flutuar');$('compact').hidden=false;compact(wasCompact)
  },{once:true})
 }
}
