"""Revisão local, restrita ao computador do revisor. Leitor, teste de patch e entrega de textos."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import envio, planilha, patch, ocr, subprocess
import csv, gzip, hashlib, io, json, re, secrets, sys, tempfile, threading, time, webbrowser
from originais import Locres
from revisao import ROOT, ler, codigo, mostrar, ALTERNATIVAS, cenas, compativel, flexivel, sem_tratamentos, sem_rubis

A=ROOT/'apoio'
LOCAL=ROOT/'.local'
B=ROOT.parent/'versoes/demo-4379410-26911277'
R=ROOT.parent/'revisao02'
TOKEN=secrets.token_hex(24)
LOCK=threading.Lock()
HASH={'ja':'0cd13fdf28bd88a9fbeaff6e9f77b9a76360f3f48db6e16d974b629c7e171064',
      'en':'ca0e90459c1509c375a943310c31019937687e63a57cda766e397e1492da60ac'}
def versao():
    arquivos=('painel.py','envio.py','revisao.py','patch.py','painel.html','jogo.js','simular.js','partida.js','historia.js','historia.json','temas.css')
    return tuple(hashlib.sha256((A/nome).read_bytes()).digest() for nome in arquivos)


VERSAO=versao()


@contextmanager
def operacao():
    # A trava da pasta também protege duas instâncias abertas pelo .cmd.
    with LOCK, patch.bloquear(LOCAL/'painel.lock','Outra janela está trabalhando nesta pasta. Aguarde e tente novamente.'):
        if versao()!=VERSAO:
            raise ValueError('O painel foi atualizado em outra janela. Copie o texto pendente e reabra Abrir painel.cmd antes de continuar.')
        yield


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
    from revisao import referencias, mapa_rubis, leitura_em_prosa
    fontes=referencias(pontos)
    rubis=mapa_rubis()
    contexto={k:'  ·  '.join(s for s in campos if s and s not in ('None','base','TALKER')) for k,campos in cenas().items()}
    import patch as pacote
    instalado=pacote.textos_instalados()
    patch=instalado or ler_json(R/'progresso.json')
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
    planilha.catalogo(pontos)
    dados=[]
    for k,(rel,n,t) in pontos.items():
        par=fontes.get(k,{})
        jp=par.get('jp','')
        en=par.get('en','')
        ref=patch.get(k,'' if patch else None)
        if instalado and not t and ref==en:ref=''
        dados.append([k,rel,n,jp,en,t,ref,contexto.get(k,''),meta[k][1],None,medidas.get(k),cenas().get(k),flexivel(k,meta[k][2],meta[k][1]),sum(a.count('\n') for a in ALTERNATIVAS[k]) if k in ALTERNATIVAS else None])
        if k in rubis and not leitura_em_prosa(k,t):
            dados[-1].append(dict(pares=[sorted(pares) for pares in rubis[k]],instalado=bool(instalado),interfaceRubis=getattr(instalado,'rubis',False)))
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
    elif sem_rubis(k,t) is None:
        raise ValueError('Confira a grafia, a leitura e a ordem dos rubis pelo JP. Para 霊子虚構世界, use Mundo Virtual de Spiritrons. Consulte a tabela em REVISAO-EM-JOGO.md. Mantenha as cores por fora e a pontuação depois de </ruby>.')
    elif sem_tratamentos(k,t) is None:
        raise ValueError('Edite as duas opções no formato <honorific m=masculino f=feminino>. Mantenha a quantidade de seletores, m= antes de f= e as duas opções preenchidas, sem comandos ou quebras internas.')
    elif not compativel(k,t,*meta[k][1:]):
        if flexivel(k,meta[k][2],meta[k][1]):
            raise ValueError('Use até três linhas sem linhas vazias e sem adicionar comandos.')
        if k in ALTERNATIVAS:
            raise ValueError('Preserve os comandos e as pausas. Use as quebras do EN ou a disposição alternativa recebida.')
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
            return self.responder((A/'painel.html').read_bytes().replace(b'__JOGO__',(A/'jogo.js').read_bytes()).replace(b'__TEMAS__',(A/'temas.css').read_bytes()).replace(b'__ORDEM__',(A/'historia.js').read_bytes().replace(b'__HISTORIA__',(A/'historia.json').read_bytes())).replace(b'__PARTIDA__',(A/'partida.js').read_bytes()).replace(b'__SIMULADOR__',(A/'simular.js').read_bytes()).replace(b'__CHAVE__',TOKEN.encode()).replace(b'__RAIZ__',ROOT.as_uri()[len('file:///'):].encode()),'text/html; charset=utf-8')
        if self.path=='/fonte':
            p=B/'originais/Record/Content/Record/UI/Font/Font_Alphabet/FONT_RobotoCondensed_Regular.ufont'
            if p.is_file():
                buf=p.read_bytes()
                if hashlib.sha256(buf).hexdigest()=='2af71369b6e1ab597407c5d720ca6e3fcf33554762c14953aa21dbb8667c55f0':
                    return self.responder(buf,'font/ttf')
            return self.send_error(404)
        if self.path=='/pasta' and self.headers.get('X-Local')==TOKEN:
            return self.responder(json.dumps({'pasta':patch.detectar()}).encode())
        if self.path=='/divisao' and self.headers.get('X-Local')==TOKEN:
            with LOCK:arquivos=planilha.catalogo(pontos)
            return self.responder(json.dumps(dict(arquivos=arquivos,url=planilha.PLANILHA)).encode(),z=True)
        if self.path=='/equipe' and self.headers.get('X-Local')==TOKEN:
            try:
                return self.responder(json.dumps(planilha.consultar()).encode(),z=True)
            except (ValueError, OSError, csv.Error):
                return self.responder(b'{}',status=503)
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
        if not self.permitido() or self.path not in ('/salvar','/conferir','/publicar','/atualizar','/ocr/pt','/ocr/ja','/instalar','/restaurar') or self.headers.get('Origin')!='http://'+host or self.headers.get('X-Local')!=TOKEN:
            return self.send_error(403)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if self.path.startswith('/ocr/'):
                if not 0<size<=8_000_000:raise ValueError('Reduza a área selecionada.')
                texto=ocr.reconhecer(self.rfile.read(size),self.path[5:])
                return self.responder(json.dumps({'texto':texto}).encode())
            if not 0<size<150000:raise ValueError('Tamanho inválido.')
            obj=json.loads(self.rfile.read(size))
            if self.path=='/atualizar':
                with operacao():
                    resposta=envio.atualizar(pontos)
                    if resposta['mudou']:
                        self.server.reiniciar='--reiniciar' in sys.argv
                        resposta['reiniciar']=self.server.reiniciar
                        try:self.responder(json.dumps(resposta).encode())
                        finally:self.server.shutdown()
                        return
                return self.responder(json.dumps(resposta).encode())
            if self.path in ('/conferir','/publicar'):
                with operacao():
                    resposta=envio.verificar(pontos) if self.path=='/conferir' else envio.enviar(pontos,obj)
                return self.responder(json.dumps(resposta).encode())
            if self.path in ('/instalar','/restaurar'):
                if not patch.LOCK.acquire(blocking=False):raise ValueError('Outra instalação está em andamento.')
                try:
                    with operacao():
                        texto=patch.aplicar(self.path[1:],obj['pasta'],pontos)
                        atual=patch.textos_instalados(obj['pasta'])
                        for row in dados:
                            if row[1].startswith('Textos/'):
                                row[6]=atual.get(row[0],'')
                                if len(row)>14:row[14].update(instalado=bool(atual),interfaceRubis=getattr(atual,'rubis',False))
                                if not row[5] and row[6]==row[4]:row[6]=''
                        refs={r[0]:r[6] for r in dados if r[6] and r[1].startswith('Textos/')}
                    return self.responder(json.dumps({'texto':texto,'refs':refs,'interfaceRubis':getattr(atual,'rubis',False)}).encode(),z=True)
                finally:patch.LOCK.release()
            with operacao():t=salvar(obj['id'],obj['antes'],obj['texto'])
            self.responder(json.dumps({'texto':t}).encode())
        except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError,AttributeError) as exc:
            mensagem=str(exc)
            if isinstance(exc,PermissionError):
                mensagem='Acesso negado. Confira a permissão da pasta e se outro programa está usando o arquivo.'
            elif isinstance(exc,OSError) and exc.errno==28:
                mensagem='Faltou espaço em disco. Libere espaço antes de tentar novamente.'
            self.responder(json.dumps({'erro':mensagem}).encode(),status=409)

if __name__=='__main__':
    pontos,meta,dados,imagens=estado()
    indice={row[0]:row for row in dados}
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        host='127.0.0.1:'+str(server.server_port)
        print('http://'+host+'/',flush=True)
        if '--sem-abrir' not in sys.argv:webbrowser.open('http://'+host+'/')
        try:server.serve_forever()
        except KeyboardInterrupt:pass
    if getattr(server,"reiniciar",False):sys.exit(42)
