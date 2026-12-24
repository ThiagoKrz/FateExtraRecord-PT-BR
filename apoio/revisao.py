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

COR=re.compile(r'<color=[A-Z0-9_]+>|</color>')
INICIO_COR=re.compile(r'<\s*/?\s*color\b',re.I)

def sem_cores(t,permitidas):
    aberta=None
    for inicio in INICIO_COR.finditer(t):
        m=COR.match(t,inicio.start())
        if not m:return None
        if m[0]=='</color>':
            if aberta is None or not t[aberta:m.start()].strip():return None
            aberta=None
        elif aberta is not None or m[0] not in permitidas:return None
        else:aberta=m.end()
    return COR.sub('',t) if aberta is None else None

@functools.lru_cache(maxsize=1)
def formatos_dialogo():
    # Só a apresentação é flexível. Nunca descarte comandos de execução.
    formatos={}
    with (ROOT/'apoio/referencias.jsonl').open(encoding='utf-8-sig') as arquivo:
        for linha in arquivo:
            if '<' not in linha:continue
            k,jp,en=json.loads(linha)
            if k not in cenas() and '<honorific ' not in en:continue
            cores=set(COR.findall(jp+en))
            base=sem_cores(en,cores)
            livre=base is not None and all(not tag.startswith('<') or tag.startswith((
                    '<honorific ','<heroine ','<servant ','<servant_rank>',
                    '<fullname>','<givenname>','<familyname>','<SwitchText='))
                    for tag in TAGS.findall(base))
            formatos[k]=(estrutura(en)[1],cores,SELETOR.sub('x',en),livre)
    return formatos

def flexivel(k,tags,quebras):
    if quebras>2 or k not in cenas():return False
    tipo=cenas()[k][2]
    if not (tipo in ('MESSAGE','FIELD_TALK','NARRATE') or tipo.startswith('MESSAGE_')):return False
    if not tags:return True
    formato=formatos_dialogo().get(k)
    return bool(formato and formato[0]==tags and formato[3])

ALTERNATIVAS=json.loads((ROOT/'apoio/quebras.json').read_bytes())

# Referência de usos anteriores. A quantidade de seletores é decisão de quem revisa.
TRATAMENTOS=json.loads((ROOT/'apoio/tratamentos.json').read_bytes())

SELETOR=re.compile(r'<honorific m=([^<>=\r\n|{}]+?) f=([^<>=\r\n|{}]+)>')
INICIO_SELETOR=re.compile(r'<\s*/?\s*honorific\b',re.I)

def fala(k):
    return k in cenas() or k.startswith(('EVENT_','SCENE_','NPC_','AV_','BV_','CV_','SERVANT_'))

def sem_tratamentos(k,t):
    if not INICIO_SELETOR.search(t):return t
    if not (fala(k) or k in TRATAMENTOS or k in formatos_dialogo()):return None
    for inicio in INICIO_SELETOR.finditer(t):
        m=SELETOR.match(t,inicio.start())
        if not m or any(not v.strip() or TAGS.search(v) for v in m.groups()):
            return None
    # Compare só os controles. Um marcador evita juntar tokens separados pelo seletor.
    return SELETOR.sub('x',t)

# Sugestões editoriais por contexto do JP, sem impor a redação em PT-BR.
INICIO_RUBI=re.compile(r'<\s*/?\s*ruby\b',re.I)
RUBI=re.compile(r'<ruby=([^<>\r\n]+)>([^<>\r\n]+)</ruby>')
PARES={
    ('魔術師','ウィザード'):{('Wizard','Mago'),('Wizard','Maga'),('Wizards','Magos'),('Wizards','Magas')},
    ('最上級のハッカー','ウィザード'):{('Wizard','Hacker de Primeira Classe')},
    ('視力','ひかり'):{('luz','visão')},
    ('霊子虚構世界','ＳＥ．ＲＡ．ＰＨ'):{('SE.RA.PH','Mundo Virtual de Spiritrons')},
    ('霊子虚構世界','セラフ'):{('SE.RA.PH','Mundo Virtual de Spiritrons')},
    ('猶予期間','モラトリアム'):{('Moratorium','período de preparação'),('Moratorium','Período de preparação')},
    ('暗号鍵','トリガーキー'):{('Trigger Key','Chave Criptográfica')},
    ('１つ目の暗号鍵','プライマリトリガー'):{('Primary Trigger','primeira Chave Criptográfica')},
    ('２つ目の暗号鍵','セカンダリトリガー'):{('Secondary Trigger','segunda Chave Criptográfica')},
    ('犬','チャッピー'):{('Chappy','cachorro')},
    ('友人','トウマ'):{('Touma','amigo')},
    ('転校生','レオ'):{('Leo','aluno novo')},
    ('あの男','シンジ'):{('Shinji','aquele sujeito')},
    ('奏者','マスター'):{('Mestre','Maestro')},
    ('ご主人様','マスター'):{('Mestre','meu amo'),('Mestre','Meu amo')},
    ('閨の準備','ベッドメイク'):{('arrumo a cama','preparo o leito')},
    ('正体','なまえ'):{('nome','identidade')},
    ('魔術師','メイガス'):{('Magus','Mago'),('Magi','Magos')},
    ('魔術師','ハッカー'):{('hacker','Mago'),('hackers','Magos')},
    ('魔術師','キャスター'):{('Caster','Mago')},
    ('現代の魔術','ハッキング'):{('hacking','magia moderna')},
    ('最先端の魔術','ハッキング'):{('hacking','magia de ponta')},
    ('電脳','オン'):{('ON','virtual')},
    ('現実','オフ'):{('OFF','real')},
    ('聖杯','ムーンセル'):{('Moon Cell','Santo Graal')},
    ('電脳死','ゲームオーバー'):{('GAME OVER','morte digital')},
    ('失格','ゲームオーバー'):{('GAME OVER','desclassificação')},
    ('やり直し','コンテニュー'):{('CONTINUE','tentar de novo')},
    ('聖杯戦争','ころしあい'):{('matança','Guerra do Santo Graal')},
    ('聖杯戦争','このゲーム'):{('este jogo','Guerra do Santo Graal')},
    ('聖杯戦争','たたかい'):{('batalha','Guerra do Santo Graal')},
    ('聖杯','オタカラ'):{('tesouro','Santo Graal')},
    ('シンジの天才的な壁','シンジ・ザ・ジーニアスウォール'):{('Shinji the Genius Wall','Muralha Genial do Shinji')},
    ('お宝','まりょく'):{('energia mágica','tesouro')},
    ('魔力','ねんりょう'):{('combustível','energia mágica')},
    ('魔力','タマ'):{('munição','energia mágica')},
    ('魔力','リソース'):{('recurso','energia mágica')},
    # Fantasmas Nobres. A mesma base pode ter leituras diferentes.
    ('無限の剣製','アンリミテッド・ブレイドワークス'):{('Unlimited Blade Works','Criação Infinita de Espadas')},
    ('刺し穿つ死棘の槍','ゲイ・ボルク'):{('Gáe Bolg','Lança Farpada que Perfura com a Morte')},
    ('熾天覆う七つの円環','ロー・アイアス'):{('Rho Aias','Sete Anéis que Embalam os Céus Ardentes')},
    ('熾天覆う七つの円環','ロー・セブン・アイアス'):{('Rho Seven Aias','Sete Anéis que Embalam os Céus Ardentes')},
    ('熾天覆う五つの円環','ロー・ファイブ・アイアス'):{('Rho Five Aias','Cinco Anéis que Embalam os Céus Ardentes')},
    ('招き蕩う黄金劇場','アエストゥス・ドムス・アウレア'):{('Aestus Domus Aurea','Teatro Dourado da Sedução')},
    ('黄金鹿と嵐の夜','ゴールデン・ワイルドハント'):{('Golden Wild Hunt','A Corça Dourada e a Noite de Tormenta')},
    ('祈りの弓','イー・バウ'):{('Yew Bow','Arco da Oração')},
    ('永久機関・少女帝国','クイーンズ・グラスゲーム'):{('Queen’s Glass Game','Moto-Perpétuo — Império das Meninas')},
    ('血の姉妹','プルート・ディ・シェヴェスタァ'):{('Blut die Schwester','Irmãs de Sangue')},
    ('无二打','にのうちいらず'):{('Ni no Uchi Irazu','Um Golpe Basta')},
    ('軍神五兵','ゴッド・フォース'):{('God Force','Cinco Armas do Deus da Guerra')},
    ('軍神五兵','ゴッドフォース'):{('God Force','Cinco Armas do Deus da Guerra')},
    ('転輪する勝利の剣','エクスカリバー・ガラティーン'):{('Excalibur Galatine','Espada Giratória da Vitória')},
    ('転輪する勝利の剣','ガラティーン'):{('Galatine','Espada Giratória da Vitória')},
    ('串刺城塞','カズィクル・ベイ'):{('Kazikli Bey','Fortaleza das Estacas')},
    ('一に還る転生','アミタ・アミターバ'):{('Amita Amitabha','Reencarnação que Retorna ao Uno')},
    ('童女謳う華の帝政','ラウス・セント・クラウディウス'):{('Laus Saint Claudius','Império em Flor que a Donzela Canta')},
    ('赤原猟犬','フルンディング'):{('Hrunting','Cão de Caça da Planície Rubra')},
    ('偽・螺旋剣','カラドボルグⅡ'):{('Caladbolg II','Falsa Espada Espiral')},
    ('偽・螺旋剣','カラドボルグ'):{('Caladbolg','Falsa Espada Espiral')},
    ('水天日光天照八野鎮石','すいてんにっこうあまてらすやのしずいし'):{('Suiten Nikkō Amaterasu Yano Shizuishi','Água e Céu, Sol de Amaterasu — Pedra que Serena Oito Campos')},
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

def leitura_em_prosa(k,t):
    # A revisão humana expressa 視力 (ひかり) sem marcação neste parágrafo.
    return (k=='EVENT_00_01_16_0010_06' and t.endswith('meus olhos nunca viram a luz.\r\nEu nasci cego.')
            and not re.search(r'</?ruby\b',t,re.I))

def sem_rubis(k,t):
    if not INICIO_RUBI.search(t):return t
    if not (fala(k) or k in mapa_rubis()):return None
    for leitura,base in RUBI.findall(t):
        if not leitura.strip() or not base.strip() or TAGS.search(leitura) or TAGS.search(base):
            return None
    base=RUBI.sub(r'\2',t)
    return None if INICIO_RUBI.search(base) else base

def erro_edicao(k,t,quebras,tags):
    texto=sem_rubis(k,t)
    if texto is None:
        return 'Use <ruby=leitura>texto</ruby> em uma fala, sem comandos internos. Deixe a cor por fora.'
    # Valide ambos no original. Retirar o rubi antes esconderia um rubi dentro de m= ou f=.
    if sem_tratamentos(k,t) is None:
        return 'Use <honorific m=masculino f=feminino> com as duas formas preenchidas, sem comandos ou quebras internas.'
    if re.search(r'<[^<>]*<\s*(?:ruby|honorific|color)\b',t,re.I):
        return 'Deixe o rubi, o seletor e a cor fora dos parâmetros de outros comandos.'
    base=SELETOR.sub('x',texto)
    livre=flexivel(k,tags,quebras)
    n,assinatura=estrutura(base)
    if livre or assinatura!=tags:
        # Compare o EN e o PT sem seletores e, nos diálogos curtos, sem destaques.
        formato=formatos_dialogo().get(k)
        if formato and formato[0]==tags:
            _,cores,original,_=formato
            tags=estrutura(COR.sub('',original) if livre else original)[1]
        else:
            cores=set()
        if livre:
            base=sem_cores(base,cores)
            if base is None:return 'Use as cores do JP ou do EN, com texto entre <color=...> e </color>.'
            assinatura=estrutura(base)[1]
    if assinatura!=tags:
        return 'Preserve os comandos e variáveis da fala na ordem original.'
    if n==quebras:return None
    if livre:
        if n>2 or not all(l.strip() for l in t.split('\n')):
            return 'Use até três linhas sem linhas vazias.'
        return None
    if k in ALTERNATIVAS:
        if re.findall(r'<keywait>|\n+',t.replace('\r',''))==ALTERNATIVAS[k]:return None
        return 'Preserve as pausas e as quebras do EN ou da disposição alternativa.'
    return f'Este formato exige {quebras} quebra(s) de linha.'

def compativel(k,t,quebras,tags):
    return erro_edicao(k,t,quebras,tags) is None

def erros_patch(verificar,k,en,pt):
    # A compilação integral também passa aqui os textos EN sem tradução.
    if en==pt:return verificar(en,pt)
    quebras,tags=estrutura(en)
    problema=erro_edicao(k,pt,quebras,tags)
    if problema:return [problema]
    # Apenas a comparação usa a forma simplificada. O pacote recebe o PT-BR completo.
    original=SELETOR.sub('x',en)
    base=SELETOR.sub('x',RUBI.sub(r'\2',pt))
    if flexivel(k,tags,quebras):
        original,base=COR.sub('',original),COR.sub('',base)
    problemas=verificar(original,base)
    return [] if problemas==['quebras'] else problemas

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
            if t:
                if rel.startswith('Imagens/'):
                    problema='O rótulo ocupa uma só linha.' if '\n' in t else None
                else:
                    problema=erro_edicao(k,t,quebras,tags)
                if problema:erros.append(f'{onde}: {problema}')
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
