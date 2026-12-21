"""Divisão da equipe. Somente leitura da planilha pública. Python 3.10+."""
import csv
import io
import json
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

PLANILHA = 'https://docs.google.com/spreadsheets/d/1G22ASNigXnCVlxNJaxfyPU6LtyWdH_W4-3QoWNKX-38'
ABAS = {'Demo': '441206858', 'Compartilhados': '442927811',
        'Imagens': '475648734', 'Pós-demo': '1684069630'}
MAPA = json.loads(Path(__file__).with_name('divisao.json').read_bytes())


def catalogo(pontos):
    totais = Counter(rel for rel, _, _ in pontos.values())
    if totais != Counter({path: d['entradas'] for path, d in MAPA.items()}):
        raise ValueError('A divisão dos arquivos mudou. Confira apoio/divisao.json.')
    preenchidos = Counter(rel for rel, _, t in pontos.values() if t)
    return {path: dict(d, pt=preenchidos[path], gid=ABAS[d['aba']])
            for path, d in MAPA.items()}


def interpretar(aba, conteudo):
    dados = list(csv.reader(io.StringIO(conteudo)))
    esperados = {(d['area'], d['trecho']): path for path, d in MAPA.items() if d['aba'] == aba}
    if len(dados) < 9 or dados[7][2:10] != ['Trecho no GitHub', 'Responsável', 'Etapa',
            'Entradas', 'PT-BR', 'Último ID revisado', 'Branch ou PR', 'Observações']:
        raise ValueError(aba)
    resultado = {}
    for i, linha in enumerate(dados[8:], 9):
        if not any(linha):
            continue
        if len(linha) < 10:
            raise ValueError(aba)
        _, area, nome, pessoa, etapa, n, pt, ultimo, branch, nota = (v.strip() for v in linha[:10])
        path = esperados.get((area, nome))
        if not path or path in resultado or int(n.replace('.', '')) != MAPA[path]['entradas']:
            raise ValueError(aba)
        resultado[path] = dict(linha=i, pessoa=pessoa, etapa=etapa, ultimo=ultimo,
                               branch=branch, nota=nota, informado=int(pt.replace('.', '') or 0))
    if len(resultado) != len(esperados):
        raise ValueError(aba)
    return resultado


def ler_aba(aba):
    # Não envia nomes, IDs, textos locais ou credenciais ao Google.
    url = f'{PLANILHA}/export?format=csv&gid={ABAS[aba]}&v={int(time.time() // 30)}'
    with urlopen(url, timeout=8) as resposta:
        conteudo = resposta.read(1_000_001)
    if len(conteudo) > 1_000_000:
        raise ValueError(aba)
    return interpretar(aba, conteudo.decode('utf-8-sig'))


def consultar():
    with ThreadPoolExecutor(max_workers=4) as pool:
        return {k: v for aba in pool.map(ler_aba, ABAS) for k, v in aba.items()}
