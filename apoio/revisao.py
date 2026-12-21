"""Valida e localiza as linhas de edição. Requer apenas Python 3.10+."""
import csv, functools, hashlib, json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "apoio" / "estrutura.json"
TAGS = re.compile(r'<[^<>]*>|\{[^{}\r\n]+\}|%\d*\$?[sdiuf]|\[[A-Z_][A-Z_0-9.:/=-]*\]')
def estrutura(text):
    partes = []
    for tag in TAGS.findall(text):
        if tag.startswith(('<servant ', '<honorific ', '<heroine ')):
            tag = tag.split(' ', 1)[0] + ''.join(re.findall(r' ([mf012])=', tag))
        partes.append(tag)
    partes.extend(re.findall(r'<growl>[^<]+</growl>', text))
    resumo = hashlib.sha256('\0'.join(partes).encode()).hexdigest()[:20] if partes else ''
    return [text.count('\n'), resumo]

@functools.lru_cache(maxsize=1)
def cenas():
    with (ROOT/'apoio/cenas.tsv').open(encoding='utf8',newline='') as f:
        return {k:campos+[""]*(5-len(campos)) for k,*campos in csv.reader(f,delimiter='\t')}

def flexivel(k,tags,quebras):
    return (not tags and quebras<=2 and k.startswith(('EVENT_','NPC_'))
            and k in cenas() and cenas()[k][2] in ('MESSAGE','FIELD_TALK','NARRATE'))

ALTERNATIVAS=json.loads((ROOT/'apoio/quebras.json').read_bytes())

# O JP distingue o tratamento pessoal da Caster do título do contrato.
# Só os seletores PT-BR catalogados por ID podem ser extras em relação ao EN.
TRATAMENTOS=json.loads((ROOT/'apoio/tratamentos.json').read_bytes())

def sem_tratamentos(k,t):
    inicio=0
    partes=[]
    for tag in TRATAMENTOS.get(k,()):
        pos=t.find(tag,inicio)
        if pos<0:
            return None
        partes.append(t[inicio:pos])
        inicio=pos+len(tag)
    return ''.join(partes)+t[inicio:]

# Pares autorizados para Record. Um Wizard isolado não determina o texto-base.
RUBI=re.compile(r'<ruby=([^<>\r\n]+)>([^<>\r\n]+)</ruby>')
PARES={
    ('魔術師','ウィザード'):{('Wizard','Mago'),('Wizard','Maga'),('Wizards','Magos'),('Wizards','Magas')},
    ('最上級のハッカー','ウィザード'):{('Wizard','Hacker de Primeira Classe')},
    ('視力','ひかり'):{('luz','visão')},
}

def pares_jp(jp):
    for leitura,base in RUBI.findall(jp):
        leitura=''.join(leitura.split())
        if leitura=='ウイザード':leitura='ウィザード'
        if (base,leitura) in PARES:yield PARES[base,leitura]

@functools.lru_cache(maxsize=1)
def mapa_rubis():
    resultado={}
    with (ROOT/'apoio/referencias.jsonl').open(encoding='utf-8-sig') as arquivo:
        for linha in arquivo:
            if '<ruby=' not in linha:continue
            k,jp,_=json.loads(linha)
            pares=list(pares_jp(jp))
            if pares:resultado[k]=pares
    return resultado

def sem_rubis(k,t):
    esperados=mapa_rubis().get(k,())
    if not esperados and '<ruby' not in t and '</ruby' not in t:return t
    pares=RUBI.findall(t)
    if len(pares)!=len(esperados) or any(p not in opcoes for p,opcoes in zip(pares,esperados)):
        return None
    base=RUBI.sub(r'\2',t)
    if re.search(r'</?ruby\b',base,re.I):return None
    return base

def base_controles(k,t):
    # Verifique os pares antes de retirar seletores, sem aceitar rubis aninhados.
    base=sem_rubis(k,t)
    return None if base is None else sem_tratamentos(k,base)

def compativel(k,t,quebras,tags):
    base=base_controles(k,t)
    if base is None:return False
    n,assinatura=estrutura(base)
    if assinatura!=tags:return False
    if n==quebras:return True
    if k in ALTERNATIVAS:
        return re.findall(r'<keywait>|\n+',t.replace('\r',''))==ALTERNATIVAS[k]
    return flexivel(k,tags,quebras) and n<=2 and all(l.strip() for l in t.split('\n'))

def erros_patch(verificar,k,en,pt):
    # A compilação integral também passa aqui os textos EN sem tradução.
    if en==pt:return verificar(en,pt)
    base=base_controles(k,pt)
    if base is None:return ['tratamento ou rubi']
    problemas=verificar(en,base)
    if problemas==['quebras'] and compativel(k,pt,*estrutura(en)):
        return []
    return problemas

def codigo(s):
    return s.replace('\u3000',r'\u3000')

def mostrar(s):
    s=s.replace('\r\n','|')
    return re.sub('^ +| +$',lambda m:r'\s'*len(m[0]),s)

def ler(root=ROOT):
    meta=json.loads((root/'apoio/estrutura.json').read_text('utf8'))
    pontos={}
    erros=[]
    vistos={p.relative_to(root).as_posix() for d in ('Textos','Imagens') for p in (root/d).rglob('*.txt')}
    for rel in sorted(vistos-set(meta)):
        erros.append(f'{rel}: arquivo de texto fora do catálogo')
    for rel,linhas in meta.items():
        p=root/rel
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(root.resolve()):
            erros.append(f'{rel}: arquivo ausente ou externo')
            continue
        fonte=p.read_text('utf-8-sig').splitlines()
        if len(fonte)!=len(linhas):
            erros.append(f'{rel}: esperava {len(linhas)} linhas e li {len(fonte)}')
        for n,((k,obrig,quebras,tags),linha) in enumerate(zip(linhas,fonte),1):
            onde=f'{rel}:{n}'
            prefixo=codigo(k)+' ='
            if not linha.startswith(prefixo) or k in pontos:
                erros.append(f'{onde}: esperado {prefixo}')
                continue
            bruto=linha[len(prefixo):]
            t=bruto.removeprefix(' ').replace(r'\s',' ').replace('|','\r\n')
            if bruto and (not bruto.startswith(' ') or not t.strip() or bruto.endswith(' ') or bruto.startswith('  ')):
                erros.append(f'{onde}: use um espaço após = e escreva espaços nas pontas como \\s')
            if not t and obrig:
                erros.append(f'{onde}: texto do patch apagado')
            if t and (any(x in t for x in ('\x00','\ufffd','\t','\ufeff')) or '\\' in t):
                erros.append(f'{onde}: caractere ou escape inválido')
            if t and (rel.startswith('Imagens/') and '\n' in t or
                      not rel.startswith('Imagens/') and not compativel(k,t,quebras,tags)):
                erros.append(f'{onde}: revise as tags, variáveis e quebras | ({quebras})')
            pontos[k]=(rel,n,t)
    if erros:
        raise ValueError('\n'.join(erros[:15])+f'\nTotal de problemas: {len(erros)}')
    return pontos

def simples(t):
    t=RUBI.sub(r' \2 \1 ',t)
    t=re.sub(r'<honorific m=([^<>]+?) f=([^<>]+)>',r' \1 \2 ',t)
    t=re.sub(r'<[^>]*>',' ',t)
    t=unicodedata.normalize('NFD',t.casefold())
    return ' '.join(''.join(c for c in t if not unicodedata.combining(c)).split())

def referencias(pontos):
    arquivo=ROOT/'apoio/referencias.jsonl'
    buf=arquivo.read_bytes().replace(b'\r\n',b'\n')
    if hashlib.sha256(buf).hexdigest()!='81b3890b1199b7e849b2eb3a19d0d8bd54877c5a29d2f13d2a847df801db394e':
        raise ValueError('As referências JP e EN foram alteradas. Restaure apoio/referencias.jsonl pelo Git.')
    fontes={}
    for linha in buf.split(b'\n'):
        if linha:
            k,jp,en=json.loads(linha)
            fontes[k]={'jp':jp,'en':en}
    if fontes.keys()!={k for k,(rel,_,_) in pontos.items() if rel.startswith('Textos/')}:
        raise ValueError('O catálogo de textos difere das referências JP e EN.')
    return fontes

def consultar(pontos,termo):
    termo=termo.strip()
    if not termo:return
    exato=termo.replace(r'\u3000','\u3000')
    alvo=simples(termo)
    fontes=referencias(pontos)
    achados={k for k,(_,_,v) in pontos.items() if alvo and
             any(alvo in simples(s) for s in (v,codigo(k),*fontes.get(k,{}).values()))}
    if exato in pontos:achados={exato}
    for k in sorted(achados)[:40]:
        rel,n,t=pontos[k]
        print(f'\n{ROOT/rel}:{n}  {codigo(k)}')
        if k in fontes:
            for f in ('jp','en'):print(f.upper(),mostrar(fontes[k][f]))
        print('PT',mostrar(t) or '(pendente)')
    print(len(achados),'resultado(s). Até 40 por busca.')

if __name__=='__main__':
    try:
        dados=ler()
        if len(sys.argv)==1:referencias(dados)
        if len(sys.argv)>1:consultar(dados,' '.join(sys.argv[1:]))
        else:
            textos=[t for rel,n,t in dados.values() if rel.startswith('Textos/')]
            print(f'OK. {len(textos)} chaves, {sum(bool(t) for t in textos)} com PT-BR e {len(dados)-len(textos)} rótulos de imagens.')
    except (ValueError,OSError) as exc:
        raise SystemExit(str(exc))
