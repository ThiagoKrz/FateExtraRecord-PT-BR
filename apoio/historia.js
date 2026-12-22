// Modo História: a ordem dos eventos do jogo, por rota. O índice só tem IDs; os textos vêm do editor.
const dadosHistoria=__HISTORIA__
const nomesServo={1:'Saber',2:'Archer',4:'Caster'},nomesParceira=['Rin','Rani']
const eventos=[],eventoDe=new Map(),mascaras=new Map(),decisoes=new Map()
let percurso,ponto
const emHistoria=()=>$('orderMode').value==='historia'
const servoAtual=()=>Number($('route').value)
const parceiraAtual=()=>Number($('heroine').value)
const rotaAtual=()=>servoAtual()<<3*parceiraAtual()
const naHistoria=r=>!!r&&eventoDe.get(r[0])?.tipo===0
const emSequencia=r=>emHistoria()&&naHistoria(r)
const permite=r=>!!(mascaras.get(r[0])&rotaAtual())
const opcoesDe=r=>dadosHistoria.escolhas[r[0]]
// Falas soltas de afinidade sem entrada em cenas.tsv, identificadas pelo diálogo.
const afinidadesAvulsas={SERVANT_FAV_0012_0012_00:4,SERVANT_FAV_0015_0071_17:2,SERVANT_FAV_0021_0020:1}
function servosDaFala(r){
 const m=mascaras.get(r[0])
 if(m)return (m|m>>3)&7 // junta as possibilidades de Rin e Rani
 const variante=r[11]?.[1]
 if(variante==='Emi')return 2
 if(variante==='Tam')return 4
 // A coluna base também contém falas comuns nas missões.
 if(variante==='base'&&r[0].startsWith('SERVANT_FAV_'))return 1
 return afinidadesAvulsas[r[0]]||7
}
const lembrar=(nome,valor)=>{document.cookie='record_'+nome+'='+encodeURIComponent(valor)+'; SameSite=Strict; Path=/; Max-Age=31536000'}
const lembrado=nome=>{
 const v=document.cookie.match(new RegExp('(?:^|; )record_'+nome+'=([^;]+)'))?.[1]
 return v&&decodeURIComponent(v)
}
function montarPercurso(){
 const fora=new Set()
 for(const [k,i] of decisoes)for(const x of dadosHistoria.escolhas[k][i][1])fora.add(x)
 const linhas=[],faixas=new Map()
 for(const ev of eventos){
  if(ev.tipo)continue
  if(!faixas.has(ev.capitulo))faixas.set(ev.capitulo,[linhas.length,0])
  for(const r of ev.linhas)if(permite(r)&&!fora.has(r[0]))linhas.push(r)
  faixas.get(ev.capitulo)[1]=linhas.length
 }
 percurso={linhas,faixas,lugar:new Map(linhas.map((r,i)=>[r,i]))}
}
// A fala pedida sempre fica acessível: muda a rota ou solta a resposta que a escondia.
function garantir(r){
 let mudou=!percurso,aviso=''
 if(!permite(r)){
  const m=mascaras.get(r[0]),s=servoAtual(),p=parceiraAtual()
  const rotas=[[s,1-p],...[1,2,4].map(x=>[x,p]),...[1,2,4].map(x=>[x,1-p])]
  const [servo,parceira]=rotas.find(([x,y])=>m&(x<<3*y))
  $('route').value=servo;$('heroine').value=parceira
  lembrar('route',servo);lembrar('heroine',parceira)
  aviso='Esta fala é de outra rota. Rota trocada para '+nomesServo[servo]+' · '+nomesParceira[parceira]+'.'
  mudou=true
 }
 for(const [k,i] of [...decisoes])if(dadosHistoria.escolhas[k][i][1].includes(r[0])){decisoes.delete(k);mudou=true}
 if(mudou)montarPercurso()
 return aviso
}
function trajeto(r){
 garantir(r)
 const [ini,fim]=percurso.faixas.get(eventoDe.get(r[0]).capitulo)
 return {linhas:percurso.linhas,pos:percurso.lugar.get(r),ini,fim}
}
function seguirHistoria(r){
 clearTimeout(timer)
 const aviso=garantir(r)
 buscaAmpla();focoAutomatico=true;$('q').value=''
 hits=eventoDe.get(r[0]).linhas.filter(x=>percurso.lugar.has(x))
 lim=Math.max(100,hits.indexOf(r)+1)
 showSelected(r)
 if(aviso)msg(aviso)
 view.querySelector('.active')?.scrollIntoView({block:'nearest'})
}
// Falas repetidas em vários pontos: vale a da rota atual mais próxima de onde a revisão está.
function desempatar(achados){
 if(!emHistoria()||!achados.length)return achados
 const perto=achados.filter(m=>achados[0].score-m.score<.065)
 const daRota=perto.filter(m=>naHistoria(m.r)&&permite(m.r))
 if(!daRota.length||daRota[0].score-daRota.at(-1).score>=.02)return achados
 const ordem=new Map(eventos.flatMap(ev=>ev.linhas).map((r,i)=>[r,i])),aqui=ordem.get(naHistoria(cur)?cur:ponto)??0
 const custo=m=>{const d=ordem.get(m.r)-aqui;return d<0?-2*d:d}
 const certo=daRota.reduce((a,b)=>custo(b)<custo(a)?b:a)
 return [certo,...achados.filter(m=>m!==certo&&!perto.includes(m))]
}
function responder(r,i){
 if(!confirmMove())return
 if(decisoes.get(r[0])===i){decisoes.delete(r[0]);montarPercurso();seguirHistoria(r);return}
 decisoes.set(r[0],i);montarPercurso()
 const alvo=byId.get(opcoesDe(r)[i][0])
 const proxima=alvo&&percurso.lugar.has(alvo)?alvo:percurso.linhas[percurso.lugar.get(r)+1]
 seguirHistoria(proxima||r)
}
const nomeCapitulo=c=>board[eventos.find(ev=>ev.capitulo===c).linhas[0][1]].area
function listarCenas(c){
 const normais=[],soltas=[]
 for(const ev of eventos){
  if(ev.capitulo!==c)continue
  const r=ev.linhas.find(permite)
  if(!r)continue
  const texto=visible(r[5]||r[4]||r[3]).slice(0,52)
  ;(ev.tipo?soltas:normais).push(new Option([actor(r),texto||ev.nome].filter(Boolean).join(' · '),r[0]))
 }
 normais.forEach((o,i)=>{o.textContent=(i+1)+'. '+o.textContent})
 const extra=view.createElement('optgroup')
 extra.label='Repetições e cenas sem posição confirmada'
 extra.append(...soltas)
 $('storyScene').replaceChildren(new Option('Ir para a cena…',''),...normais,...(soltas.length?[extra]:[]))
}
let cenasListadas=''
function mostrarHistoria(r){
 const ligado=emHistoria(),dentro=emSequencia(r)
 $('storyBox').hidden=!ligado
 $('storyBack').hidden=!ligado||dentro
 $('decisions').replaceChildren()
 if(!ligado)return
 $('storyRoute').textContent=nomesServo[servoAtual()]+' · '+nomesParceira[parceiraAtual()]
 const ev=eventoDe.get(r[0]),capitulo=ev?.capitulo||eventoDe.get(ponto?.[0])?.capitulo||eventos[0].capitulo
 $('storyChapter').value=capitulo
 const chave=capitulo+rotaAtual()
 if(cenasListadas!==chave){listarCenas(capitulo);cenasListadas=chave}
 const inicio=ev?.linhas.find(permite)?.[0]||''
 $('storyScene').value=inicio
 $('storyNote').textContent=dentro?'':'Fora da sequência · as setas seguem o arquivo'
 if(!dentro)return
 ponto=r;lembrar('ponto',r[0])
 const opcoes=opcoesDe(r)
 if(!opcoes)return
 const rotulos=clean(r[5]||r[4]||r[3]).split('\n')
 opcoes.forEach((_,i)=>{
  const b=view.createElement('button')
  b.textContent=(i+1)+'. '+(visible(rotulos[i]||'')||'Continuar')
  b.setAttribute('aria-pressed',decisoes.get(r[0])===i)
  b.title=decisoes.get(r[0])===i?'Mostrar de novo todas as respostas':'Seguir só esta resposta'
  b.onclick=()=>responder(r,i)
  $('decisions').append(b)
 })
}
// Ao trocar de rota, fica na mesma cena; se ela não existir, vai para a próxima que existir.
function equivalente(r){
 if(permite(r))return r
 const ev=eventoDe.get(r[0]),i=ev.linhas.indexOf(r)
 const mesma=ev.linhas.map((x,j)=>[Math.abs(j-i),x]).filter(([,x])=>permite(x)).sort((a,b)=>a[0]-b[0])[0]
 if(mesma)return mesma[1]
 const demais=eventos.slice(eventos.indexOf(ev)+1).filter(x=>!x.tipo).flatMap(x=>x.linhas)
 return demais.find(permite)||percurso.linhas.at(-1)
}
function prepararHistoria(){
 for(const [capitulo,lista] of Object.entries(dadosHistoria.capitulos))for(const [nome,tipo,passos] of lista){
  const ev={capitulo,nome,tipo,linhas:[]}
  for(const [k,m] of passos){
   const r=byId.get(k)
   if(!r)continue
   ev.linhas.push(r);eventoDe.set(k,ev);mascaras.set(k,m)
  }
  if(ev.linhas.length)eventos.push(ev)
 }
 $('storyChapter').replaceChildren(...[...new Set(eventos.map(ev=>ev.capitulo))].map(c=>new Option(nomeCapitulo(c),c)))
 for(const id of ['orderMode','route','heroine']){
  const v=lembrado(id)
  if([...$(id).options].some(o=>o.value===v))$(id).value=v
  $(id).dataset.antes=$(id).value
  $(id).onchange=()=>{
   const el=$(id)
   if(!confirmMove()){el.value=el.dataset.antes;return}
   lembrar(id,el.value);lastKey=lastSuggestion=''
   if(id!=='orderMode'){
    decisoes.clear();montarPercurso()
    if(naHistoria(ponto))ponto=equivalente(ponto)
   }
   if(emHistoria())seguirHistoria(id==='orderMode'&&naHistoria(cur)?cur:naHistoria(cur)?equivalente(cur):inicioHistoria())
   else if(cur)focusFile(cur,false)
  }
  $(id).onfocus=()=>{$(id).dataset.antes=$(id).value}
 }
 ponto=byId.get(lembrado('ponto'))
 if(!naHistoria(ponto))ponto=null
 montarPercurso()
 $('storyChapter').onchange=()=>{
  const c=$('storyChapter').value
  if(confirmMove())seguirHistoria(percurso.linhas[percurso.faixas.get(c)[0]])
  else mostrarHistoria(cur)
 }
 $('storyScene').onchange=()=>{
  const r=byId.get($('storyScene').value)
  if(r&&confirmMove())focusFile(r,true)
  else mostrarHistoria(cur)
 }
 $('storyBack').onclick=()=>{if(confirmMove())seguirHistoria(inicioHistoria())}
}
const inicioHistoria=()=>ponto||percurso.linhas[0]
