"""Monta um patch de texto da demo a partir do pacote público do Fate Café."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen
import io, json, os, re, struct, subprocess, tempfile, threading, zipfile, zlib
from originais import Locres, MAGIC
from revisao import ler, referencias

NOME='Record-WindowsNoEditor_PTBR_P.pak'
ASSET='Record/Content/Localization/Game/en/Game.locres'
PAKS=Path('Record/Content/Paks')
PUBLICO='0c0b95b459cd0c848af4f0bc3252eed91c5e6298e1240c1a8e4a7896885ae2a5'
INSTALADOR='98053159b853c6c7be7838140985a01086a29cd565bd81bb7a7eb81f02239d32'
TEXTO_BASE='cce592f138171caf9d9ce72a35195a92f0ec25f073df3dbbd6c957fff9b9fb98'
INTERFACE_RUBIS={
    "Record/Content/Record/UI/UMG/CutScene/WBP_HXCutScene_MessageWindow.uasset": "5eee9bd4bed59be5abebffce18a7e27d63f52d1bbd2679809eedd6d9097b21bd",
    "Record/Content/Record/UI/UMG/CutScene/WBP_HXCutScene_MessageWindow.uexp": "0bb86f5cd3d5bfcf1198b696e8f4f4f2c904da5ba86998b496c01ea1525c4d7e",
    "Record/Content/Record/UI/UMG/Out/LogWindow/Blueprint/Child/WBP_Log_Entry_Item.uasset": "9d0aa6fe5b0ccb60f89ca28d65810ce28a02a4da656f3f8fe7495c22a90f754f",
    "Record/Content/Record/UI/UMG/Out/LogWindow/Blueprint/Child/WBP_Log_Entry_Item.uexp": "3b5938f544805f8403a41cfb0ba3f3a6732f0800fb784333e198be8efa7f5572",
    "Record/Content/Record/UI/UMG/Out/LogWindow/Blueprint/Child/WBP_Log_Entry_Item_ListView.uasset": "ddfc12b3f62821d637365f626bc41438acc11752f00f7789174f16013b121902",
    "Record/Content/Record/UI/UMG/Out/LogWindow/Blueprint/Child/WBP_Log_Entry_Item_ListView.uexp": "fe30b699b68faa3dd17fc9afe145916b23c8d312052eb6f3c4813115b4275b08"
}
ANTIGOS={'bb8f6bcbad9d30a812d2ce489580f5d3177e82bfa069f7ea44795461cc27012e',
         'f21c08d21a57b861c0fbe4254eb1bf60d676528af3b8ca30029f9248354faa34',
         'd809644942c8ee948357ef7ac2f929d659d82aefe515a5895cdd4c0e91eb54f3',
         '3d770b511dfcd856e1309d7d736961860c730641435d8519c119bc2e6d6786c2',
         '08c20ed1b2bd5e300741dbe6d259c86df9fd2b6ae5361ae046c4e1e31ecf34c3',
         'e2d61dc22192a0c4d6368f11e11ece3e086c208b16384318055d060a7c8bc49d',
         '5330205950f562cc5f500ee5bcf4017c2a4cf9425454bd54ac4da1e1d3af417f',
         'a9ae8d3c5d45e2c665b84a00c6b614fa3d9f9e9976ed91b421f99286752ca71b',
         'e6880fa8391c6125ded92995ffb8ef5706cfd3057f41948714d4632617481603',
         '56fa2a558211059c3c60d6c3fe6e64fc34dab47d89d2a2bbf9a86432c57470d7',
         'a3b4e3b83c66b98213dad2708812ce8576fe576ca5811a068fd2eb16833ff6ae',
         'd174b58d87a5652325d3e38204bd9591bd644440b2ac7b71e311bfb36ee89555',
         'a3af9f379d7f7175bcf909ff2dc09cb1f5bbf7f834fb4796e8107bd8d0480f05'}
URL_BASE=f'https://assets.fatecafe.com/downloads/fate-extra-record/FateCafe_Record_Demo_{PUBLICO[:8]}.exe'
URL_REPAK='https://github.com/trumank/repak/releases/download/v0.2.3/repak_cli-x86_64-pc-windows-msvc.zip'
FERRAMENTA='fcd538e5994b9bb833622d425ae346f4e0692f02d4b0025114a559f9b6286022'
ARTE='2efe178b30c2d9686527e02620a424a6578ebc866b2b9c161d3ab6faf41091b2'
CACHE=Path(os.environ.get('LOCALAPPDATA',Path.home()))/'FateCafe'/'RecordDemo'/'Revisao'
LOCK=threading.Lock()


def exigir(ok,msg):
    if not ok:raise ValueError(msg)


def sha(b):return sha256(b).hexdigest()


def hash_arquivo(p):
    if not p.exists():return None
    exigir(p.is_file() and not p.is_symlink() and p.stat().st_size<120_000_000,'Arquivo desconhecido. Nada foi alterado.')
    return sha(p.read_bytes())


def salvar(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as f:
        tmp=Path(f.name)
        f.write(b)
        f.flush()
        os.fsync(f.fileno())
    try:
        exigir(hash_arquivo(tmp)==sha(b),'Falha ao verificar a gravação.')
        tmp.replace(p)
    finally:tmp.unlink(missing_ok=True)


def baixar(url,limite,digest):
    try:
        with urlopen(Request(url,headers={"User-Agent":"FateCafe-Record-Revisao/1.0"}),timeout=45) as res:b=res.read(limite+1)
    except OSError as e:
        raise ValueError('Falha no download. Confira a conexão com '+url.split('/')[2]+'.') from e
    exigir(sha(b)==digest,'Download incompatível. Não foi usado.')
    return b


def ferramentas(destino):
    repak=CACHE/'repak.exe'
    if hash_arquivo(repak)!=FERRAMENTA:
        payload=baixar(URL_REPAK,10_000_000,'6720d602144d75df477a99d5bedb6ea780997546afc335901d4937cafeaa73fa')
        with zipfile.ZipFile(io.BytesIO(payload)) as z:
            for nome in ('LICENSE-MIT','LICENSE-APACHE','repak.exe'):
                salvar(CACHE/nome,z.read(nome))
    exigir(hash_arquivo(repak)==FERRAMENTA,'Ferramenta inválida.')
    base=CACHE/f'base-{PUBLICO[:8]}.pak'
    if hash_arquivo(base)!=PUBLICO:
        if hash_arquivo(destino)==PUBLICO:
            buf=destino.read_bytes()
        else:
            exe=baixar(URL_BASE,26_000_000,INSTALADOR)
            # O recurso demo.gz tem tamanho prefixado pelo .NET. Não executar o instalador.
            inicio=exe.find(b'\x1f\x8b\x08\x00\x00\x00\x00\x00')
            exigir(inicio>=4,'Recurso demo.gz ausente no instalador.')
            tamanho=struct.unpack_from('<I',exe,inicio-4)[0]
            exigir(0<tamanho<=len(exe)-inicio,'Tamanho de demo.gz inválido.')
            buf=zlib.decompress(exe[inicio:inicio+tamanho],31)
        exigir(sha(buf)==PUBLICO,'A base da demo não confere.')
        salvar(base,buf)
    return repak,base


def inteiro(n):return struct.pack('<i',n)


def codificar(s):
    if s.isascii():return inteiro(len(s)+1)+s.encode()+b'\0'
    b=s.encode('utf-16-le')+b'\0\0'
    return inteiro(-(len(b)//2))+b


def localizar(base,pontos):
    refs=referencias(pontos)
    loc=Locres(base)
    exigir(loc.sha==TEXTO_BASE,'Base de textos inesperada.')
    valores={}
    for key,old in loc.values.items():
        k=key[1]
        if k not in refs:
            valores[key]=old
            continue
        pt=pontos[k][2]
        exigir(not pt or (refs[k]['jp'] and not re.search('[⁇�\x00]',pt)), 'Confira a origem e caracteres de '+k)
        valores[key]=pt or refs[k]['en']
    exigir(set(refs)<={k[1] for k in valores},'Faltam IDs no pacote.')
    buf=bytearray(base[:loc.offset])
    ids={}
    usados=Counter(valores.values())
    for k,(a,b,_) in loc.slots.items():
        buf[a:b]=inteiro(ids.setdefault(valores[k],len(ids)))
    buf+=inteiro(len(ids))
    for s in ids:buf+=codificar(s)+inteiro(usados[s])
    check=Locres(bytes(buf))
    exigir(check.hashes==loc.hashes and check.values==valores,'A releitura do texto falhou.')
    return bytes(buf)


def verificar_rubis(pasta):
    for caminho,digest in INTERFACE_RUBIS.items():
        exigir(hash_arquivo(pasta/caminho)==digest,
               'A interface de rubis do diálogo ou do histórico não confere. Nada foi instalado.')


def compilar(destino,pontos):
    arte=sorted((k,t) for k,(rel,n,t) in pontos.items() if rel.startswith('Imagens/'))
    exigir(sha(json.dumps(arte).encode())==ARTE,'Há rótulos de imagem alterados. Peça a renderização das artes antes de instalar.')
    exe,base=ferramentas(destino)
    def executar(*args):
        try:
            subprocess.run([exe,*args],cwd=CACHE,check=True,timeout=120,stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        except subprocess.SubprocessError as e:
            raise ValueError('Falha no empacotamento. Nada foi instalado.') from e
    with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
        stage=Path(tmp)/'base'
        volta=Path(tmp)/'volta'
        pacote=Path(tmp)/NOME
        executar('unpack',base,'-o',stage,'-q')
        verificar_rubis(stage)
        arquivo=stage/ASSET
        original=arquivo.read_bytes()
        revisado=localizar(original,pontos)
        if revisado==original:
            # O repak pode reordenar arquivos. Sem edições, mantenha o PAK oficial idêntico.
            pacote_publico=base.read_bytes()
            exigir(sha(pacote_publico)==PUBLICO,'A base da demo mudou durante a montagem.')
            return pacote_publico
        arquivo.write_bytes(revisado)
        executar('pack',stage,pacote,'--version','V11','-m','../../../','-q')
        executar('unpack',pacote,'-o',volta,'-q')
        def assinatura(d):
            return {p.relative_to(d):sha(p.read_bytes()) for p in d.rglob('*') if p.is_file()}
        arquivos=assinatura(stage)
        exigir(assinatura(volta)==arquivos,'A releitura do PAK falhou.')
        return pacote.read_bytes()


def jogo_fechado():
    exe=Path(os.environ['SystemRoot'])/'System32/tasklist.exe'
    processos=subprocess.check_output([exe,'/FO','CSV','/NH'],timeout=15,
        creationflags=subprocess.CREATE_NO_WINDOW).lower()
    exigir(not re.search(rb'^"record(?:-win64-shipping)?\.exe"',processos,re.M),
           'Feche a demo antes de instalar ou restaurar.')


def raizes():
    if os.name!='nt':return
    import winreg
    steam=Path(os.environ.get('ProgramFiles(x86)','C:/Program Files (x86)'))/'Steam'
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam') as key:
            steam=Path(winreg.QueryValueEx(key,'SteamPath')[0])
    except OSError:pass
    pastas=[steam]
    vdf=steam/'steamapps/libraryfolders.vdf'
    if vdf.is_file():
        pastas.extend(Path(p.replace('\\\\','\\')) for p in re.findall(r'"path"\s+"([^"]+)"',vdf.read_text('utf8')))
    pastas.append(Path('D:/SteamLibrary'))
    for pasta in dict.fromkeys(pastas):
        yield pasta/'steamapps/common/Fate EXTRA Record Demo'


def validar(raiz):
    manifesto=raiz.parent.parent/'appmanifest_4379410.acf'
    exigir(manifesto.is_file() and (raiz/'Record.exe').is_file(),'Selecione a pasta Fate EXTRA Record Demo da Steam.')
    texto=manifesto.read_text('utf-8-sig')
    original=raiz/PAKS/'Record-WindowsNoEditor.pak'
    exigir(all(re.search('"'+k+r'"\s+"'+v+'"',texto) for k,v in
        [('appid','4379410'),('buildid','26911277'),('installdir','Fate EXTRA Record Demo')])
        and raiz.name.lower()=='fate extra record demo' and raiz.parent.name.lower()=='common'
        and original.is_file() and original.stat().st_size==20539661978,
        'É necessária a demo Steam 26911277. Confira a instalação.')
    destino=raiz/PAKS/NOME
    exigir(destino.resolve().is_relative_to(raiz.resolve()) and not destino.is_symlink(),'Caminho externo recusado.')
    return destino


def detectar():
    for path in raizes():
        try:
            validar(path)
            return str(path)
        except (ValueError,OSError):continue
    return ''


def historico(destino):
    identificador=sha(str(destino.resolve()).casefold().encode())[:20]
    return CACHE/(identificador+'.json')


class TextosInstalados(dict):
    # Mantém a comparação da fala separada da versão da interface.
    rubis=False


def textos_instalados(pasta=''):
    # Os builds do painel e do site usam V11 sem compressão. Nunca ler o PAK da Steam.
    pasta=pasta.strip().strip('"') or detectar()
    if not pasta:return {}
    try:
        arquivo=validar(Path(pasta))
        registro=historico(arquivo)
        estado=json.loads(registro.read_bytes()) if registro.exists() else {}
        digest=hash_arquivo(arquivo)
        if digest not in {PUBLICO,*ANTIGOS,*estado.get('gerados',[])}:return {}
        pak=arquivo.read_bytes()
        inicio=pak.index(MAGIC)
        _,tamanho,original,metodo=struct.unpack_from('<qqqi',pak,inicio-53)
        if metodo or tamanho!=original:return {}
        loc=Locres(pak[inicio:inicio+tamanho])
        if len(loc.values)!=45812:return {}
        textos=TextosInstalados((k[1],t) for k,t in loc.values.items())
        textos.rubis=digest==PUBLICO or (digest==estado.get('atual') and estado.get('base')==PUBLICO)
        return textos
    except (OSError,ValueError,struct.error):return {}


def trocar(destino,antes,conteudo):
    backup=CACHE/'backups'
    if antes:
        buf=destino.read_bytes()
        exigir(sha(buf)==antes,'O pacote foi modificado. Confira o jogo.')
        salvar(backup/(antes+'.bak'),buf)
    exigir(hash_arquivo(destino)==antes,'O pacote mudou antes de instalar.')
    if conteudo is None:
        destino.unlink()
        return
    try:
        salvar(destino,conteudo)
        exigir(hash_arquivo(destino)==sha(conteudo),'Falha ao conferir a instalação.')
    except Exception:
        if antes and hash_arquivo(destino)==sha(conteudo):salvar(destino,buf)
        raise


def aplicar(acao,pasta,snapshot):
    exigir(acao in ('instalar','restaurar'),'Ação desconhecida.')
    exigir(os.name=='nt','O instalador exige Windows.')
    raiz=Path(pasta.strip().strip('"') or detectar())
    exigir(raiz.is_absolute() and not raiz.drive.startswith('\\\\'),'Informe a pasta local do jogo.')
    destino=validar(raiz)
    jogo_fechado()
    registro=historico(destino)
    estado=json.loads(registro.read_bytes()) if registro.exists() else {}
    antes=hash_arquivo(destino)
    gerados=estado.get('gerados',[])
    exigir(not antes or antes in {PUBLICO,*ANTIGOS,*gerados},'Patch desconhecido. O arquivo foi preservado.')
    if acao=='restaurar':
        exigir(antes and estado.get('atual')==antes and 'anterior' in estado,'Sem instalação deste painel para desfazer.')
        anterior=estado['anterior']
        exigir(not anterior or re.fullmatch('[a-f0-9]{64}',anterior),'Histórico inválido.')
        buf=(CACHE/'backups'/(anterior+'.bak')).read_bytes() if anterior else None
        exigir(not anterior or sha(buf)==anterior,'Backup inválido.')
        jogo_fechado()
        trocar(destino,antes,buf)
        salvar(registro,json.dumps(dict(gerados=gerados)).encode())
        return 'Versão anterior restaurada.' if anterior else 'Patch de teste removido. Inglês original restaurado.'
    pontos=ler()
    exigir(pontos==snapshot,'Há alterações externas. Reinicie o painel para compilar.')
    assinatura=sha(json.dumps(sorted((k,v[2]) for k,v in pontos.items())).encode())
    if antes and antes==estado.get('atual') and assinatura==estado.get('textos') and estado.get('base')==PUBLICO:
        return 'Esta revisão já está instalada · '+antes[:8]
    buf=compilar(destino,pontos)
    novo=sha(buf)
    if antes==novo:return 'Esta revisão já está instalada · '+novo[:8]
    exigir(ler()==pontos,'Houve edições durante a compilação. Tente novamente.')
    validar(raiz)
    jogo_fechado()
    trocar(destino,antes,buf)
    try:
        salvar(registro,json.dumps(dict(atual=novo,anterior=antes,base=PUBLICO,textos=assinatura,gerados=sorted(set(gerados+[novo])))).encode())
    except (OSError,ValueError):
        trocar(destino,novo,(CACHE/'backups'/(antes+'.bak')).read_bytes() if antes else None)
        raise
    return 'Instalado e verificado · '+novo[:8]+'. Abra a demo em inglês.'
