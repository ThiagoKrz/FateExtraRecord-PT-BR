const media=matchMedia('(prefers-color-scheme: dark)')
function tema(){
 const t=$('theme').value
 view.documentElement.dataset.theme=t==='system'?(media.matches?'night':'day'):t
 document.cookie='recordEquipeTheme='+t+'; SameSite=Strict; Path=/; Max-Age=31536000'
 if(view!==document)document.documentElement.dataset.theme=view.documentElement.dataset.theme
 if(cur)simular()
}
$('theme').value=document.cookie.match(/(?:^|; )recordEquipeTheme=(night|black|day|white|system)(?:;|$)/)?.[1]||'system'
$('theme').onchange=tema;media.onchange=tema;tema()
const config={
 fala:[1800,60,3,70,'Diálogo'],
 voz:[1540,48,1,70,'Combate'],
 legenda:[1855,56,2,0,'Legendas'],
 cena:[1800,56,2,0,'Legendas localizadas'],
 livro:[3200,60,11,70,'Narração ampla'],
 livro2:[2550,60,14,70,'Narração estreita'],
 mini:[2550,60,11,70,'Minijogo'],
 livre:[1100,42,2,0,'Interface · ajustar']
}
for(let [k,p] of Object.entries(config))$('profile').add(new Option(p[4],k))
let okFonte=false, keyAtual='', preset='fala'
document.fonts.load('48px RecordLocal').then(fonts=>{okFonte=!!fonts.length;if(cur)simular()}).catch(()=>{if(cur)simular()})
function auto(id,path,v){
 if(path.startsWith('Imagens/'))return 'livre'
 if(/^(AV|BV|CV)_/.test(id))return 'voz'
 if(/^SCENE_/.test(id))return 'legenda'
 if(/^MINIGAME_/.test(id))return 'mini'
 if(/^CHARA_MATRIX_TEXT/.test(id))return 'livre'
 if(/^(EVENT_|NPC_|SERVANT_|SQ\d)/.test(id))return /<center>|<page>/i.test(v)?'livro':'fala'
 return 'livre'
}
function aplicar(){
 preset=$('profile').value==='auto'?auto(cur[0],cur[1],cur[4]||cur[5]):$('profile').value
 const [width,size,lines,spacing]=config[preset]
 $('width').value=width;$('font').value=size;$('rows').value=lines;$('spacing').value=spacing
 $('simulate').checked=true
 if(cur[10]&&$('profile').value==='auto'){
   const [w,h,t]=cur[10]
   $('width').value=w;$('font').value=t;$('rows').value=1;$('spacing').value=0
   $('simulate').checked=false
 }
}
function limitado(id){
 let e=$(id);return Math.min(+e.max,Math.max(+e.min,Number(e.value)||+e.min))
}
// A lista do JP sugere leituras. A prévia mostra o que o revisor escreveu.
function mostrarRubis(v){
 const box=$('rubyTools'),info=cur[14],editor=$('pt')
 box.hidden=!info&&!/<\s*\/?\s*ruby\b/i.test(v)
 box.replaceChildren()
 if(box.hidden)return
 const tags=s=>[...s.matchAll(/<ruby=([^<>\r\n]+)>([^<>\r\n]+)<\/ruby>/g)]
 const matches=tags(v)
 const pares=info?.pares||[]
 const valido=matches.every(m=>m[1].trim()&&m[2].trim())&&
  !/<\s*\/?\s*ruby\b/i.test(v.replace(/<ruby=[^<>\r\n]+>[^<>\r\n]+<\/ruby>/g,''))
 if(!valido){
  const aviso=view.createElement('small')
  aviso.className='warn'
  aviso.textContent='Confira o formato <ruby=leitura>texto</ruby>.'
  box.append(aviso)
  return
 }
 if(!matches.length&&!pares.length){box.hidden=true;return}
 const label=view.createElement('small')
 label.textContent='Rubi'
 box.append(label)
 function ir(pos,fim){
  editor.focus()
  editor.setSelectionRange(pos,fim)
  const pagina=v.slice(0,pos).split(/<(?:keywait|page)>/i).length-1
  if(pagina<$('page').options.length)$('page').selectedIndex=pagina
  simular();revealPreview()
 }
 if(matches.length){
  for(const m of matches){
   const b=view.createElement('button')
   japaneseInto(b,m[0])
   b.title='Localizar '+m[2]+' com leitura '+m[1]
   b.setAttribute('aria-label',b.title)
   b.onclick=()=>ir(m.index,m.index+m[0].length)
   box.append(b)
  }
  if(!info)return
  const status=view.createElement('small')
  const igual=info.instalado&&clean(cur[6]||'')===v
  status.className='push '+(igual&&info.interfaceRubis?'status':'')
  status.textContent=!info.instalado?'Patch não detectado':!info.interfaceRubis?'Atualize o patch':igual?'Rubi no patch':'Fala diferente do patch'
  status.title=info.interfaceRubis?'A versão instalada inclui rubis nos diálogos e no histórico. Confira o encaixe no jogo.':'Feche a demo e use Patch de teste → Recompilar e instalar para incluir a interface de rubis.'
  box.append(status)
  if(matches.length>=pares.length)return
 }
 const apply=view.createElement('button')
 apply.textContent='Aplicar à seleção'
 apply.disabled=pending
 apply.title='Selecione o termo em PT-BR sem as tags'
 apply.onclick=()=>{
  const a=editor.selectionStart,b=editor.selectionEnd,term=v.slice(a,b)
  const i=matches.filter(m=>m.index<a).length
  const opts=pares[i]||[]
  const pair=opts.find(([rt,base])=>term===base||term===base+' ('+rt+')')
  const prefix=v.slice(0,a)
  if(!pair||prefix.lastIndexOf('<')>prefix.lastIndexOf('>')||prefix.lastIndexOf('<ruby=')>prefix.lastIndexOf('</ruby>')){
   msg('Selecione um termo sugerido fora das tags ou digite <ruby=leitura>texto</ruby>.',true)
   return
  }
  const tag='<ruby='+pair[0]+'>'+pair[1]+'</ruby>'
  editor.setRangeText(tag,a,b,'select')
  msg('Rubi aplicado. Confira a prévia e salve.')
  update();ir(a,a+tag.length)
 }
 const hint=view.createElement('small')
 hint.className='warn'
 hint.textContent='Sugestão opcional · '+pares.map(opts=>opts.map(([rt,base])=>base+' ('+rt+')').join(' / ')).join(' → ')
 box.append(apply,hint)
}
let escolhaPrevia=0
$('previewServo').onchange=()=>{
 escolhaPrevia=Number($('previewServo').value)
 simular()
}
function servoDaPrevia(r,texto){
 const campo=$('previewServo'),permitidos=servosDaFala(r)
 const opcoes=[1,2,4].filter(s=>permitidos&s)
 const seguir=emSequencia(r)
 if(seguir)escolhaPrevia=0
 const servo=opcoes.find(s=>s===escolhaPrevia)||opcoes.find(s=>s===servoAtual())||opcoes[0]
 campo.hidden=seguir||opcoes.length===1||!/<servant(?:_(?:rank|name|fullname)>| )/i.test(texto)
 if(!campo.hidden){
   if(Number(campo.dataset.servos)!==permitidos){
     campo.replaceChildren(...opcoes.map(s=>new Option(nomesServo[s],s)))
     campo.dataset.servos=permitidos
   }
   campo.value=servo
 }
 return servo
}
function simular(){
 if(!cur)return
 if(keyAtual!==cur[0]){
   keyAtual=cur[0];$('page').replaceChildren();$('profile').value='auto';aplicar()
 }
 let v=$('pt').value, width=limitado('width'),size=limitado('font'),max=limitado('rows'),gap=limitado('spacing')*size/1000
 let canvas=$('canvas'),c=canvas.getContext('2d'),metric=cur[10]&&$('profile').value==='auto'
 const font=size+'px '+(metric?'"Arial Narrow",Arial':okFonte?'RecordLocal':'"Arial Narrow",Arial')+',sans-serif'
 c.font=font
 if('letterSpacing' in c)c.letterSpacing='0px'
 let measure=t=>c.measureText(t).width+Math.max(0,[...t].length-1)*gap
 const servo=servoDaPrevia(cur,v)
 let dyn=false,groups=false,special=false
 function expand(text){
   return text.replace(/<growl>.*?<\/growl>/gi,'♪').replace(/<(honorific|heroine|servant) ([^>]*)>/gi,(all,tag,opts)=>{
     const a=opts.split(/(?:^| )[mf012]=/).slice(1)
     if(!a.length)return ''
     if(tag==='servant')return a[Math.log2(servo)]??a[0]
     if(tag==='heroine'&&emSequencia(cur))return a[parceiraAtual()]??a[0]
     groups=true
     if($('variant').value==='max')return a.reduce((l,r)=>measure(l)>measure(r)?l:r)
     return a[+$('variant').value]??a[0]
   }).replace(/<([^<>]+)>|\{([^{}]+)\}|%\d*\$?[sdifu]/gi,(m,tag,variable)=>{
     if(tag&&/^(?:\/|color=|center|upgrade|ruby=|voice=|alert|fontSize|textoffset)/i.test(tag)){if(/ruby=|fontSize|textoffset/i.test(tag))special=true;return ''}
     dyn=true
     const name=$('hero').value.trim()||'Kishinami Hakuno'
     let x=(tag||variable||m).toLowerCase()
     if(x==='givenname')return name.split(' ').at(-1)
     if(x==='familyname')return name.split(' ')[0]
     if(x==='fullname')return name
     if(x.startsWith('img=')||x==='icon')return '◆'
     // As falas com servant_name no capítulo 1 ainda ocultam o Nome Verdadeiro.
     if(x==='servant_rank'||x==='servant_name')return nomesServo[servo]
     if(x==='servant_fullname'){
       const id={1:'0310',2:'0320',4:'0330'}[servo]
       return byId.get('CHARA_NAME_'+id)?.[5]||nomesServo[servo]
     }
     if(/num|count|turn|max|^%|^\d+$/.test(x))return '999'
     return $('replacement').value.trim()||'Efeito especial'
   })
 }
 const wrap=$('simulate').checked
 function layout(text){
   return clean(text).split(/<(?:keywait|page)>/gi).map((s,i)=>i?s.replace(/^\n{1,2}/,''):s).filter((s,i,a)=>i===0||s.trim()||i<a.length-1).map(s=>{
     // Uma leitura acompanha a base inteira, inclusive quando há espaços nela.
     const rubis=[], linhasRuby=[], lines=[]
     const marcado=s.replace(/<ruby=([^<>\n]+)>([^<>\n]+)<\/ruby>/g,(tag,rt,base,pos)=>{
       const red=s.slice(0,pos).endsWith('<color=RED>')
       const indice=rubis.push({rt,base,red})-1
       return '\uE000'+indice+'\uE001'
     })
     function texto(line,marcas){
       if(!rubis.length)return line
       let delta=0
       return line.replace(/\uE000(\d+)\uE001/g,(token,n,pos)=>{
         const r=rubis[n]
         if(!r)return token
         if(marcas)marcas.push({...r,inicio:pos+delta})
         delta+=r.base.length-token.length
         return r.base
       })
     }
     for(let line of expand(marcado).split('\n')){
       if(!wrap||measure(texto(line))<=width){lines.push(line);continue}
       let part=''
       for(const w of line.match(/\S+\s*|\s+/g)||['']){
         if(part.trim()&&measure(texto((part+w).trimEnd()))>width){lines.push(part.trimEnd());part=w}
         else part+=w
       }
       lines.push(part.trimEnd())
     }
     for(let i=0;i<lines.length;i++){
       linhasRuby[i]=[]
       lines[i]=texto(lines[i],linhasRuby[i])
     }
     let sizes=lines.map(measure)
     return {lines,linhasRuby,sizes,peak:Math.max(...sizes),center:s.includes('<center>')}
   })
 }
 const pages=layout(v),flags=[dyn,groups,special],orig=layout(cur[4])
 let first=pages.findIndex(p=>p.peak>width+0.1||p.lines.length>max)
 if($('page').options.length!==pages.length){
   $('page').replaceChildren(...pages.map((p,i)=>new Option('Página '+(i+1)+' / '+pages.length,i)))
   $('page').selectedIndex=Math.max(0,first)
 }
 $('page').hidden=pages.length<2
 let ix=$('page').selectedIndex,p=pages[ix]||pages[0]
 const bad=first>=0, near=pages.some(x=>x.peak>width*.90)
 const status=!v?'':bad?'bad':near||flags[0]||flags[2]?'warn':'ok'
 $('level').className=status;$('measure').className=status
 $('level').textContent=!v?'':bad?'Risco de corte':near?'Margem < 10%':flags[0]||flags[2]?'Conferir variáveis':'Cabe na prévia'
 let worst=bad?pages[first]:p
 let advice=[]
 if(bad){
   if(pages.length>1)advice.push('Página '+(first+1))
   if(worst.lines.length>max)advice.push('excede em '+(worst.lines.length-max)+' linha(s)')
   if(worst.peak>width+.1)advice.push('passa da borda em '+Math.ceil(worst.peak-width)+' px')
 }else if(near)advice.push('Margem inferior a 10%')
 if(flags[0])advice.push('valores simulados')
 if(flags[1])advice.push('variante simulada')
 if(p.linhasRuby.some(l=>l.length))advice.push('rubi simulado')
 if(flags[2])advice.push('estilo especial')
 $('measure').textContent=v?[p.lines.length+' / '+max+' linhas',Math.ceil(p.peak)+' / '+width+' px',...advice].join(' · '):'Digite o PT-BR para simular a caixa.'
 const sample=orig[ix]||orig[0]
 const source=metric?'Imagem · ajuste automático do desenho':config[preset][4]
 $('legend').textContent=source+' · '+(metric?'fonte aproximada':okFonte?'Roboto Condensed local':'fonte aproximada')+' · '+size+' px'+(cur[4]?' · EN estimado em '+sample.lines.length+' linha(s)':'')+'. '+(preset==='livre'&&!metric?'Medidas genéricas. Ajuste para a tela. ':'')+'Prévia estimada. Confira a quebra no jogo.'
 const comRubi=p.linhasRuby.some(l=>l.length)
 const topo=comRubi?Math.ceil(size*.5):0
 let lineH=Math.ceil(size*1.26)+topo,count=Math.min(Math.max(max,p.lines.length),max+3)
 const scale=Math.min(3,Math.max(1,1200/width),4000/width,2500/(count*lineH+16))
 canvas.width=Math.ceil((width+8)*scale);canvas.height=Math.ceil((count*lineH+12)*scale)
 c.scale(scale,scale);c.translate(4,5);c.font=font;c.textBaseline='middle'
 if('letterSpacing' in c)c.letterSpacing=gap+'px'
 let white=view.documentElement.dataset.theme==='white'
 const danger=white?'#9b1010':'#ff989b'
 c.strokeStyle=bad?danger:white?'#142841':'#72c9ee';c.setLineDash([9,7]);c.lineWidth=2
 c.strokeRect(0,0,width,lineH*max);c.setLineDash([])
 p.lines.slice(0,count).forEach((line,i)=>{
   let exceeded=i>=max||p.sizes[i]>width+.1
   c.fillStyle=exceeded?danger:white?'#090909':'#fff'
   let x=p.center?Math.max(0,(width-p.sizes[i])/2):0
   const y=lineH*(i+0.5)+topo/2
   c.fillText(line,x,y)
   for(const {rt,base,inicio,red} of p.linhasRuby[i]){
     const left=x+c.measureText(line.slice(0,inicio)).width
     const span=c.measureText(base).width
     c.save()
     if(red&&!exceeded){
       c.fillStyle=white?'#b90019':'#ff9a97'
       c.fillText(base,left,y)
     }
     c.font=font.replace(/^\d+(?:\.\d+)?px/,Math.round(size*.46)+'px')
     if('letterSpacing' in c)c.letterSpacing='0px'
     c.textAlign='center'
     c.fillText(rt,left+span/2,lineH*i+topo*.55,span)
     c.restore()
   }
 })
 if(p.lines.length>count)$('measure').textContent+=' · prévia abreviada'
 $('preview').hidden=!v
}
$('profile').onchange=()=>{aplicar();simular()}
for(const k of ['font','width','rows','spacing','hero','replacement','simulate','variant','page'])$(k).oninput=simular
