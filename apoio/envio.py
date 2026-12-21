"""Entrega assistida de alterações de tradução no clone da equipe."""
from hashlib import sha256
import os, re, shutil, subprocess, time
from revisao import ROOT, ler, referencias

REPO='https://github.com/ThiagoKrz/FateExtraRecord-PT-BR'
ORIGENS={REPO,REPO+'.git','git@github.com:ThiagoKrz/FateExtraRecord-PT-BR.git'}


def git(*args):
    exe=shutil.which('git')
    if not exe:
        raise ValueError('Instale o Git e abra o clone da equipe.')
    r=subprocess.run([exe,*args],cwd=ROOT,stdin=subprocess.DEVNULL,capture_output=True,
        creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),
        env={**os.environ,'GIT_TERMINAL_PROMPT':'0','GCM_INTERACTIVE':'never'},
        timeout=90)
    if r.returncode:
        raise ValueError('O Git não conseguiu executar '+args[0]+'. Confira o clone, a conta e as permissões pelo VS Code.')
    return r.stdout.decode('utf8','replace').rstrip('\r\n')


def diff(*args):
    return set(git('diff','--no-ext-diff','--name-only','-z',*args).split('\0'))-{''}


def verificar(snapshot):
    if not (ROOT/'.git').exists():
        raise ValueError('Abra o projeto clonado pelo Git. O ZIP permite revisar e instalar localmente.')
    if git('remote','get-url','--push','--all','origin') not in ORIGENS:
        raise ValueError('Envio pelo painel disponível apenas no clone oficial. Para forks use o VS Code.')
    branch=git('branch','--show-current')
    if branch!='main' and not branch.startswith('revisao/'):
        raise ValueError('Abra a main ou sua branch revisao/ no VS Code.')
    if diff('--cached'):
        raise ValueError('Há arquivos preparados no Git. Finalize essa alteração no VS Code primeiro.')
    if git('ls-files','-u') or any((ROOT/'.git'/flag).exists() for flag in
            ('MERGE_HEAD','CHERRY_PICK_HEAD','rebase-merge','rebase-apply','REVERT_HEAD')):
        raise ValueError('Resolva os conflitos pelo VS Code.')
    pontos=ler()
    referencias(pontos)
    if pontos!=snapshot:raise ValueError('Os textos mudaram fora do painel. Reinicie e confira a revisão.')
    base=git('merge-base','origin/main','HEAD')
    head=git('rev-parse','HEAD')
    if branch=='main' and head!=base:
        raise ValueError('Há commits locais na main. Separe as alterações pelo VS Code.')
    permitidos={p for p,_,_ in pontos.values()}
    novos=diff('HEAD')
    if novos-permitidos:
        raise ValueError('Há arquivos alterados fora da tradução. Confira e separe as mudanças pelo VS Code.')
    # Verificar também commits intermediários, mesmo se algum arquivo tiver sido revertido.
    if head!=base:
        if git('rev-list','--merges',base+'..HEAD'):
            raise ValueError('A branch tem merges. Confira o histórico e envie pelo VS Code.')
        historico=set(git('log','--no-renames','-z','--format=','--name-only',base+'..HEAD').split('\0'))-{''}
        if historico-permitidos:
            raise ValueError('A branch contém outros tipos de alteração. Envie pelo VS Code.')
    anteriores=diff(base,'HEAD')
    arquivos=sorted(anteriores|novos)
    if not arquivos:raise ValueError('Não há alterações de texto ou imagem para enviar.')
    assinatura=sha256((head+branch+base).encode())
    for path in arquivos:
        assinatura.update(path.encode())
        assinatura.update((ROOT/path).read_bytes())
    return dict(branch=branch,head=head,arquivos=arquivos,novos=sorted(novos),assinatura=assinatura.hexdigest(),
                sugestao='revisao/minha-revisao-'+time.strftime('%m%d-%H%M%S') if branch=='main' else branch)


def enviar(snapshot,pedido):
    estado=verificar(snapshot)
    if pedido['assinatura']!=estado['assinatura']:
        raise ValueError('Os arquivos mudaram. Confira a lista novamente.')
    nome=pedido['branch'].strip()
    if not re.fullmatch(r'revisao/[a-zA-Z0-9][a-zA-Z0-9._/-]{0,88}',nome):
        raise ValueError('Use um nome como revisao/ph-prologo-01.')
    git('check-ref-format','--branch',nome)
    if estado['branch']=='main':
        if git('ls-remote','--heads','origin','refs/heads/'+nome):
            raise ValueError('Essa branch já existe no GitHub. Escolha outro nome.')
        git('switch','-c',nome)
    elif nome!=estado['branch']:
        raise ValueError('Confirme a branch atual no VS Code.')
    if git('rev-parse','HEAD')!=estado['head'] or git('branch','--show-current')!=nome:
        raise ValueError('A branch mudou durante a preparação. Confira o Git.')
    if estado['novos']:
        git('commit','--only','-m','Revisa textos de Fate/EXTRA Record · '+nome.split('/',1)[1],
            '--',*estado['novos'])
    if git('branch','--show-current')!=nome or diff('HEAD'):
        raise ValueError('A cópia mudou. Confira antes de enviar.')
    commit=git('rev-parse','HEAD')
    if git('remote','get-url','--push','--all','origin') not in ORIGENS or ler()!=snapshot:
        raise ValueError('A cópia mudou. Confira o clone antes de enviar.')
    if estado['novos']:
        if (git('rev-parse',commit+'^')!=estado['head']
                or diff(estado['head'],commit)!=set(estado['novos'])):
            raise ValueError('O commit divergiu da prévia. Confira as alterações pelo VS Code.')
    elif commit!=estado['head']:
        raise ValueError('O commit mudou. Confira a revisão no VS Code.')
    try:
        git('push','--set-upstream','--no-follow-tags','origin','refs/heads/'+nome+':refs/heads/'+nome)
    except (ValueError,subprocess.TimeoutExpired) as e:
        raise ValueError('O commit está salvo em '+nome+'. Confira a conta e o acesso pelo VS Code. Tente publicar a mesma branch sem forçar.') from e
    return dict(link=REPO+'/tree/'+nome,commit=git('rev-parse','--short','HEAD'))
