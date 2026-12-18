"""Configura referências locais já disponíveis ao revisor. Não importa jogos, chaves ou executáveis."""
import sys, hashlib
from pathlib import Path
from painel import LOCAL, HASH
if len(sys.argv)!=2:
    raise SystemExit('Informe a pasta Game que contém ja/Game.locres e en/Game.locres.')
pasta=Path(sys.argv[1]).resolve(strict=True)
for lang,digest in HASH.items():
    if hashlib.sha256((pasta/lang/'Game.locres').read_bytes()).hexdigest()!=digest:
        raise SystemExit(f'Confira a build 26911277 e o idioma {lang}. Nenhuma configuração foi alterada.')
LOCAL.mkdir(parents=True,exist_ok=True)
(LOCAL/'fontes.txt').write_text(str(pasta),'utf8')
print('JP e EN conferidos. Reinicie o painel.')
