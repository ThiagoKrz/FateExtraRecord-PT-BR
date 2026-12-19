"""Revisão local, restrita ao computador do revisor. A única gravação é uma linha PT-BR."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import csv, gzip, hashlib, io, json, re, secrets, sys, tempfile, threading, time, webbrowser
from originais import Locres
from revisao import ROOT, ler, codigo, mostrar, estrutura

A=ROOT/'apoio'
LOCAL=ROOT/'.local'
B=ROOT.parent/'versoes/demo-4379410-26911277'
R=ROOT.parent/'revisao02'
TOKEN=secrets.token_hex(24)
LOCK=threading.Lock()
HASH={'ja':'0cd13fdf28bd88a9fbeaff6e9f77b9a76360f3f48db6e16d974b629c7e171064',
      'en':'ca0e90459c1509c375a943310c31019937687e63a57cda766e397e1492da60ac'}
def ler_json(p):
    return json.loads(p.read_bytes()) if p.exists() else {}
def original(path):
    for d in [B/'originais',LOCAL]:
        if (d/path).is_file():return (d/path).read_bytes()
    return None
def base():
    fontes={}
    for idioma,dig in HASH.items():
        rel='Record/Content/Localization/Game/'+idioma+'/Game.locres'
        buf=original(rel)
        if buf is None and (LOCAL/'fontes.txt').is_file():
            buf=(Path((LOCAL/'fontes.txt').read_text('utf8'))/idioma/'Game.locres').read_bytes()
        if buf is None and (LOCAL/idioma/'Game.locres').is_file():
            buf=(LOCAL/idioma/'Game.locres').read_bytes()
        if buf is None:
            print('Para comparar com o jogo, leia a seção de fontes locais no README.')
            continue
        if hashlib.sha256(buf).hexdigest()!=dig:raise ValueError('Versão diferente da demo 26911277 em '+idioma)
        fontes[idioma]={k[1]:s for k,s in Locres(buf).values.items()}
    return fontes

def estado():
    pontos=ler()
    meta={k:reg for linhas in ler_json(A/'estrutura.json').values() for k,*reg in linhas}
    from revisao import referencias
    fontes=referencias(pontos)
    cenas={}
    if (R/'locutores.tsv').exists():
        with (R/'locutores.tsv').open(encoding='utf-8-sig') as f:
            for r in csv.reader(f,delimiter='\t'):
                if len(r)>=7:cenas[r[0]]='  ·  '.join(s for s in r[2:7] if s and s not in ('None','base','TALKER'))
    patch=ler_json(R/'progresso.json')
    imagens=ler_json(A/'imagens.json')
    arte={}
    for row in ler_json(R/'ui-equipe/faixas.json'):
        i=row['id']
        if i>=2000:continue
        arte[f'FAIXA_{i:04}']=row['texto']
    guias=R/'ui-equipe/caixas.tsv'
    if guias.exists():
        cont={}
        for l in guias.read_text('utf8').splitlines():
            i,*_,t=l.split('\t')
            if not t:continue
            cont[i]=cont.get(i,0)+1
            arte[f'TUT_{i}_{cont[i]:03}']=t
    patch.update(arte)
    medidas={}
    for line in (A/'guias.tsv').read_text('utf8').splitlines():
        i,key,x,y,w,h,tam,*_=line.split('\t')
        if key!='-':medidas[key]=[int(w)-4,int(h),int(tam)]
    for line in (A/'faixas.tsv').read_text('utf8').splitlines():
        i,key,w,h,x,y,cw,ch,*_=line.split('\t')
        medidas[key]=[int(cw),int(ch),int(ch)]
    dados=[]
    for k,(rel,n,t) in pontos.items():
        par=fontes.get(k,{})
        jp=par.get('jp','')
        en=par.get('en','')
        dados.append([k,rel,n,jp,en,t,patch.get(k,'' if patch else None),cenas.get(k,''),meta[k][1],None,medidas.get(k)])
    return pontos,meta,dados,imagens

def salvar(k,prev,t):
    if k not in pontos or not isinstance(t,str) or not isinstance(prev,str):raise ValueError('Seleção inválida.')
    rel,n,pt=pontos[k]
    t=t.replace('\r\n','\n').replace('\n','\r\n')
    if not t.strip() or any(c in t for c in ('|','\0','\t','\ufffd','\ufeff','\\')) or len(t.splitlines())>t.count('\n')+1:
        raise ValueError('Use Enter para as quebras. Retire barras, tabulações e caracteres inválidos.')
    if any(ord(c)<32 and c not in '\n\r' or c in '\u2028\u2029\x85' for c in t) or '\r' in t.replace('\r\n',''):raise ValueError('Controle inválido.')
    if rel.startswith('Imagens/'):
        if '\n' in t:raise ValueError('O rótulo da imagem ocupa uma só linha.')
    elif estrutura(t)!=meta[k][1:]:
        raise ValueError('Mantenha os comandos na mesma ordem e exatamente '+str(meta[k][1])+' quebra(s) de linha.')
    p=ROOT/rel
    if p.is_symlink() or not p.resolve().is_relative_to(ROOT):raise ValueError('Caminho inválido.')
    original=p.read_bytes()
    rows=original.decode('utf-8-sig').splitlines(keepends=True)
    prefix=codigo(k)+' ='
    expected=prefix+(' '+mostrar(pt) if pt else '')
    if prev.replace('\r\n','\n')!=pt.replace('\r\n','\n') or len(rows)<n or rows[n-1].rstrip('\r\n')!=expected:
        raise ValueError('A linha mudou em outro editor. Copie sua proposta, reinicie o painel e compare antes de salvar.')
    if pt==t:return pt
    final=rows[n-1][len(expected):]
    rows[n-1]=prefix+' '+mostrar(t)+final
    backup=LOCAL/'historico'/rel
    backup.parent.mkdir(exist_ok=True,parents=True)
    with backup.with_name(backup.name+'.'+str(time.time_ns())).open('xb') as f:f.write(original)
    with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as f:
        tmp=Path(f.name)
        f.write(''.join(rows).encode('utf-8-sig' if original.startswith(b'\xef\xbb\xbf') else 'utf8'))
    try:
        if p.read_bytes()!=original:raise ValueError('O arquivo mudou durante a gravação.')
        tmp.replace(p)
    finally:tmp.unlink(missing_ok=True)
    pontos[k]=(rel,n,t)
    indice[k][5]=t
    return t

def figura(i,lang):
    from PIL import Image
    if i not in imagens or lang not in ('ja','en','pt'):raise ValueError()
    if lang=='ja' and int(i)>2000:i=str(int(i)-1)
    path,w,h,off=imagens[i]
    if not path.startswith('Record/Content/') or '..' in path or not path.endswith('.uexp'):raise ValueError()
    p=B/'interface_orig'/path
    if lang=='pt':p=R/'ui-equipe/visual'/path
    if not p.is_file():return None
    img=Image.frombytes('RGBA',(w,h),p.read_bytes()[off:off+4*w*h],'raw','BGRA')
    out=io.BytesIO();img.save(out,format='PNG')
    return out.getvalue()

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def responder(self,b,mime='application/json',status=200,z=False):
        self.send_response(status)
        if z:
            b=gzip.compress(b,compresslevel=1)
            self.send_header('Content-Encoding','gzip')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(b)))
        self.end_headers()
        self.wfile.write(b)
    def permitido(self):
        return self.headers.get('Host')==host and self.headers.get('Sec-Fetch-Site','none') in ('none','same-origin')
    def do_GET(self):
        if not self.permitido():return self.send_error(403)
        if self.path=='/':
            return self.responder((A/'painel.html').read_bytes().replace(b'__TEMAS__',(A/'temas.css').read_bytes()).replace(b'__SIMULADOR__',(A/'simular.js').read_bytes()).replace(b'__CHAVE__',TOKEN.encode()).replace(b'__RAIZ__',ROOT.as_uri()[len('file:///'):].encode()),'text/html; charset=utf-8')
        if self.path=='/fonte':
            p=B/'originais/Record/Content/Record/UI/Font/Font_Alphabet/FONT_RobotoCondensed_Regular.ufont'
            if p.is_file():
                buf=p.read_bytes()
                if hashlib.sha256(buf).hexdigest()=='2af71369b6e1ab597407c5d720ca6e3fcf33554762c14953aa21dbb8667c55f0':
                    return self.responder(buf,'font/ttf')
            return self.send_error(404)
        if self.path=='/dados' and self.headers.get('X-Local')==TOKEN:
            with LOCK:buf=json.dumps(dados,ensure_ascii=False,separators=(',',':')).encode()
            return self.responder(buf,z=True)
        m=re.fullmatch('/imagem/([0-9]+)/(ja|en|pt)',self.path)
        if m:
            try:buf=figura(*m.groups())
            except (ImportError,ValueError,OSError,KeyError):buf=None
            if buf:return self.responder(buf,'image/png')
        self.send_error(404)
    def do_POST(self):
        if not self.permitido() or self.path!='/salvar' or self.headers.get('Origin')!='http://'+host or self.headers.get('X-Local')!=TOKEN:
            return self.send_error(403)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<150000:raise ValueError('Tamanho inválido.')
            obj=json.loads(self.rfile.read(size))
            with LOCK:t=salvar(obj['id'],obj['antes'],obj['texto'])
            self.responder(json.dumps({'texto':t}).encode())
        except (OSError,ValueError,TypeError,KeyError) as exc:
            self.responder(json.dumps({'erro':str(exc)}).encode(),status=409)

if __name__=='__main__':
    pontos,meta,dados,imagens=estado()
    indice={row[0]:row for row in dados}
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        host='127.0.0.1:'+str(server.server_port)
        print('http://'+host+'/',flush=True)
        if '--sem-abrir' not in sys.argv:webbrowser.open('http://'+host+'/')
        try:server.serve_forever()
        except KeyboardInterrupt:pass
