"""Valida e localiza as linhas de edição. Requer apenas Python 3.10+."""
import hashlib, json, re, sys, unicodedata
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
                      not rel.startswith('Imagens/') and estrutura(t)!=[quebras,tags]):
                erros.append(f'{onde}: revise as tags, variáveis e quebras | ({quebras})')
            pontos[k]=(rel,n,t)
    if erros:
        raise ValueError('\n'.join(erros[:15])+f'\nTotal de problemas: {len(erros)}')
    return pontos

def simples(t):
    t=re.sub(r'<[^>]*>',' ',t)
    t=unicodedata.normalize('NFD',t.casefold())
    return ' '.join(''.join(c for c in t if not unicodedata.combining(c)).split())

def consultar(pontos,termo):
    # O cache externo e as referências nunca são copiados para a árvore do Git.
    base=ROOT.parent/'versoes/demo-4379410-26911277/base'
    externo=ROOT/'.local/base'
    if externo.exists():base=externo
    termo=termo.strip()
    if not termo:return
    exato=termo.replace(r'\u3000','\u3000')
    alvo=simples(termo)
    achados={k for k,(_,_,v) in pontos.items() if alvo and (alvo in simples(v) or alvo in simples(codigo(k)))}
    fontes={}
    for p in sorted(base.rglob('*.jsonl')):
        for l in p.read_text('utf-8-sig').splitlines():
            r=json.loads(l)
            k=r['key']
            if k not in pontos:continue
            if k==exato or k in achados or (alvo and any(alvo in simples(r[x]) for x in ('jp','en'))):
                fontes[k]=r
                achados.add(k)
    if exato in pontos:achados={exato}
    for k in sorted(achados)[:40]:
        rel,n,t=pontos[k]
        print(f'\n{ROOT/rel}:{n}  {codigo(k)}')
        if k in fontes:
            for f in ('jp','en'):print(f.upper(),mostrar(fontes[k][f]))
        print('PT',mostrar(t) or '(pendente)')
    print(len(achados),'resultado(s). Até 40 por busca.')
    if not base.exists():print('Sem base local JP/EN. A busca consultou apenas o projeto PT-BR.')

if __name__=='__main__':
    try:
        dados=ler()
        if len(sys.argv)>1:consultar(dados,' '.join(sys.argv[1:]))
        else:
            textos=[t for rel,n,t in dados.values() if rel.startswith('Textos/')]
            print(f'OK. {len(textos)} chaves, {sum(bool(t) for t in textos)} com PT-BR e {len(dados)-len(textos)} rótulos de imagens.')
    except (ValueError,OSError) as exc:
        raise SystemExit(str(exc))
