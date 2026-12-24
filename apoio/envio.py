"""Entrega assistida de alterações de tradução no clone da equipe."""
from hashlib import sha256
from pathlib import Path
import os, re, shutil, subprocess, time
from revisao import ROOT, ler, referencias

REPO='https://github.com/ThiagoKrz/FateExtraRecord-PT-BR'
ORIGENS={REPO,REPO+'.git','git@github.com:ThiagoKrz/FateExtraRecord-PT-BR.git'}


def git(*args):
    exe=shutil.which('git')
    if not exe:
        raise ValueError('Instale o Git e abra o clone da equipe.')
    try:
        r=subprocess.run([exe,*args],cwd=ROOT,stdin=subprocess.DEVNULL,capture_output=True,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),
            env={**os.environ,'GIT_TERMINAL_PROMPT':'0','GCM_INTERACTIVE':'never'},
            timeout=90)
    except subprocess.TimeoutExpired as exc:
        raise ValueError('O Git demorou para responder. Confira a conexão e o estado da branch no VS Code antes de repetir.') from exc
    if r.returncode:
        if args[0]=='commit' and b'identity' in r.stderr.lower():
            raise ValueError('Configure o nome e o e-mail do Git no VS Code antes de enviar. As edições continuam salvas.')
        if args[0] in ('fetch','ls-remote'):
            raise ValueError('Não consegui consultar o GitHub. Confira a internet e o acesso ao repositório no VS Code. Suas edições foram preservadas.')
        raise ValueError('O Git não conseguiu executar '+args[0]+'. Confira o clone, a conta e as permissões pelo VS Code.')
    return r.stdout.decode('utf8','replace').rstrip('\r\n')


def diff(*args):
    return set(git('diff','--no-ext-diff','--no-renames','--name-only','-z',*args).split('\0'))-{''}


def conferir_operacao():
    # Em um worktree, .git é um arquivo e os marcadores ficam no gitdir real.
    # O Git do MSYS devolve /d/... para caminhos absolutos, inválido no Python do Windows.
    pasta=ROOT/git('rev-parse','--path-format=relative','--git-dir')
    if git('ls-files','-u'):
        raise ValueError('Há conflitos. No VS Code, abra Controle do Código-Fonte (Ctrl+Shift+G) e resolva os arquivos em conflito antes de continuar.')
    if (pasta/'MERGE_HEAD').exists():
        raise ValueError('Há uma mesclagem em andamento. No VS Code, abra Ctrl+Shift+G, confira as mudanças e conclua a mesclagem. Depois reabra o painel. Arquivos vindos da main também podem aparecer nessa lista.')
    if any((pasta/flag).exists() for flag in ('CHERRY_PICK_HEAD','rebase-merge','rebase-apply','REVERT_HEAD','sequencer')):
        raise ValueError('Há uma operação do Git em andamento. Conclua a operação no VS Code e reabra o painel.')


def preparados():
    return diff('--cached')


def historico_seguro(base,head,permitidos):
    # Compare o resultado com a integração calculada pelo Git. O VS Code pode
    # incluir textos do revisor no commit que traz o painel da main.
    intervalo=base+'..'+head
    for commit in git('rev-list','--merges',intervalo).splitlines():
        pais=git('show','-s','--format=%P',commit).split()
        if len(pais)!=2 or git('merge-base',pais[1],'origin/main')!=pais[1]:
            raise ValueError('Há uma mesclagem de outra branch. Confira o histórico pelo VS Code.')
        try:
            esperado=git('merge-tree','--write-tree',*pais)
        except ValueError as err:
            raise ValueError('A mesclagem exigiu resolver conflitos. Confira a revisão pelo VS Code.') from err
        if diff(esperado,commit)-permitidos:
            raise ValueError('A mesclagem contém mudanças fora da revisão. Confira o histórico pelo VS Code.')
    historico=set(git('log','--no-merges','--no-renames','-z','--format=','--name-only',intervalo).split('\0'))-{''}
    if historico-permitidos:
        raise ValueError('A branch contém outros tipos de alteração. Confira pelo VS Code.')


def atualizar(snapshot):
    if not (ROOT/'.git').exists():
        raise ValueError('Abra o clone do GitHub. O ZIP não permite atualizar a branch.')
    if git('remote','get-url','--all','origin') not in ORIGENS:
        raise ValueError('A atualização só está disponível no clone oficial do projeto.')
    branch=git('branch','--show-current')
    if branch!='main' and not branch.startswith('revisao/'):
        raise ValueError('Selecione a main ou sua branch revisao/ no VS Code.')
    head=git('rev-parse','HEAD')
    def conferir():
        if git('branch','--show-current')!=branch or git('rev-parse','HEAD')!=head:
            raise ValueError('A branch mudou. Reinicie o painel antes de atualizar.')
        conferir_operacao()
        if preparados():
            raise ValueError('Há arquivos preparados. Envie sua revisão primeiro ou use o botão − em Alterações Preparadas no VS Code para manter as edições fora do commit.')
    conferir()
    git('fetch','--no-tags','origin','refs/heads/main:refs/remotes/origin/main')
    alvo=git('rev-parse','origin/main')
    base=git('merge-base',head,alvo)
    conferir()
    permitidos={p for p,_,_ in snapshot.values()}
    if branch=='main' and head!=base:
        raise ValueError('A main tem commits locais. Confira o histórico pelo VS Code.')
    if base==alvo:
        if ler()!=snapshot:
            raise ValueError('Os arquivos mudaram fora do painel. Reabra o painel antes de continuar.')
        return dict(branch=branch,mudou=False,commit=head[:8])
    if head!=base:
        historico_seguro(base,head,permitidos)
        try:git('merge-tree','--write-tree',head,alvo)
        except ValueError as e:
            raise ValueError('Não foi possível mesclar automaticamente. Confira possíveis conflitos no VS Code. Sua branch foi preservada.') from e
    locais=diff('HEAD')
    if locais-permitidos or ler()!=snapshot:
        raise ValueError('Há alterações fora do painel. Confira o VS Code e reinicie o painel.')
    if locais & diff('--no-renames',base,alvo):
        raise ValueError('A main também mudou um arquivo que você editou. Salve sua revisão em um commit pelo VS Code e tente de novo.')
    conferir()
    if diff('HEAD')!=locais or ler()!=snapshot:
        raise ValueError('A revisão mudou durante a atualização. Reabra o painel para conferir as edições.')
    try:
        git('merge','--no-autostash','--no-edit','--ff-only' if head==base else '--no-ff',alvo)
    except ValueError as e:
        raise ValueError('O Git interrompeu a atualização. Confira a branch e os arquivos no VS Code antes de continuar.') from e
    return dict(branch=branch,mudou=True,commit=git('rev-parse','--short','HEAD'))


def remoto(branch):
    ref='refs/heads/'+branch
    linhas=git('ls-remote','--heads','origin',ref).splitlines()
    return next((linha.split('\t')[0] for linha in linhas if linha.endswith('\t'+ref)),'')


def pendentes(branch,head,base,publicado):
    if not publicado:
        return diff(base,head)
    if publicado==head:
        return set()
    try:
        ancestral=git('merge-base',publicado,head)
    except ValueError:
        ancestral=None
    if ancestral!=publicado:
        raise ValueError('Há commits de '+branch+' no GitHub que faltam nesta cópia. Salve suas edições, faça Pull dessa branch no VS Code e reabra o painel. Nada foi enviado.')
    # Desconsidere o que chegou da main. Inclua também a reversão de uma
    # alteração que já estava na branch remota, mas ainda não entrou na main.
    comum=git('merge-base',publicado,'origin/main')
    return diff(publicado,head) & (diff(base,head) | diff(comum,publicado))


def verificar(snapshot):
    if not (ROOT/'.git').exists():
        raise ValueError('Abra o projeto clonado pelo Git. O ZIP permite revisar e instalar localmente.')
    if git('remote','get-url','--push','--all','origin') not in ORIGENS or git('remote','get-url','--all','origin') not in ORIGENS:
        raise ValueError('Envio pelo painel disponível apenas no clone oficial. Para forks use o VS Code.')
    branch=git('branch','--show-current')
    if branch!='main' and not branch.startswith('revisao/'):
        raise ValueError('Abra a main ou sua branch revisao/ no VS Code.')
    conferir_operacao()
    indice=preparados()
    permitidos={p for p,_,_ in snapshot.values()}
    fora=indice-permitidos
    if fora:
        raise ValueError('Arquivo preparado fora da revisão: '+min(fora)+'. No VS Code (Ctrl+Shift+G), confira o arquivo e faça um commit separado. Nada foi enviado.')
    parciais=indice & diff()
    if parciais:
        raise ValueError('Há duas versões de '+min(parciais)+'. No VS Code (Ctrl+Shift+G), confira as diferenças. Para enviar o arquivo inteiro, clique em + na versão em Alterações e tente de novo. Para enviar só uma parte, use o VS Code.')
    pontos=ler()
    referencias(pontos)
    if pontos!=snapshot:raise ValueError('Os textos mudaram fora do painel. Reinicie e confira a revisão.')
    base=git('merge-base','origin/main','HEAD')
    head=git('rev-parse','HEAD')
    if branch=='main' and head!=base:
        raise ValueError('Há commits locais na main. Separe as alterações pelo VS Code.')
    locais=diff('HEAD')
    if locais-permitidos or indice-locais:
        raise ValueError('Há arquivos alterados fora da tradução. Confira e separe as mudanças pelo VS Code.')
    # Verificar também commits intermediários, mesmo se algum arquivo tiver sido revertido.
    if head!=base:
        historico_seguro(base,head,permitidos)
    publicado=remoto(branch) if branch!='main' else ''
    anteriores=pendentes(branch,head,base,publicado)
    if anteriores-permitidos:
        raise ValueError('O envio inclui arquivos fora da revisão. Confira o histórico no VS Code.')
    # Respeite a seleção já feita no VS Code. Os demais rascunhos ficam no disco.
    # Depois de um commit parcial, o Git limpa o índice. Se o push falhar,
    # a próxima tentativa deve continuar deixando os rascunhos de fora.
    reenvio=bool(anteriores and not indice and (ROOT/'.local'/'reenvio'/head).is_file())
    novos=set() if reenvio else (indice or locais)
    restantes=locais-novos
    arquivos=sorted(anteriores|novos)
    if not arquivos:raise ValueError('Não há alterações de texto ou imagem para enviar.')
    assinatura=sha256((head+branch+base+publicado).encode())
    assinatura.update(b'reenvio' if reenvio else b'normal')
    assinatura.update(git('diff','--cached','--raw','--no-abbrev','--no-renames','-z').encode())
    for path in sorted(set(arquivos)|restantes):
        assinatura.update(path.encode())
        assinatura.update((ROOT/path).read_bytes())
    return dict(branch=branch,head=head,arquivos=arquivos,novos=sorted(novos),assinatura=assinatura.hexdigest(),
                preparados=sorted(indice),restantes=sorted(restantes),reenvio=reenvio,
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
        if remoto(nome):
            raise ValueError('Essa branch já existe no GitHub. Escolha outro nome.')
        git('switch','-c',nome)
    elif nome!=estado['branch']:
        raise ValueError('Confirme a branch atual no VS Code.')
    if git('rev-parse','HEAD')!=estado['head'] or git('branch','--show-current')!=nome:
        raise ValueError('A branch mudou durante a preparação. Confira o Git.')
    conferir_operacao()
    indice=preparados()
    if indice!=set(estado['preparados']) or (indice & diff()):
        raise ValueError('A seleção do VS Code mudou. Confira a lista novamente.')
    if ler()!=snapshot:
        raise ValueError('A revisão mudou desde a prévia. Reabra o painel antes de enviar.')
    if estado['novos']:
        git('commit','--only','-m','Revisa textos de Fate/EXTRA Record · '+nome.split('/',1)[1],
            '--',*estado['novos'])
    if git('branch','--show-current')!=nome or diff('HEAD')!=set(estado['restantes']) or preparados():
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
    if git('rev-parse','refs/heads/'+nome)!=commit:
        raise ValueError('A branch mudou. Confira a prévia antes de enviar.')
    marcador=ROOT/'.local'/'reenvio'/commit
    if estado['restantes']:
        marcador.parent.mkdir(parents=True,exist_ok=True)
        marcador.touch()
    try:
        git('push','--set-upstream','--no-follow-tags','origin','refs/heads/'+nome+':refs/heads/'+nome)
    except (ValueError,subprocess.TimeoutExpired) as e:
        # Uma queda depois do recebimento pelo servidor também devolve erro.
        try:confirmado=remoto(nome)==commit
        except ValueError:confirmado=False
        if not confirmado:
            raise ValueError('O commit está salvo em '+nome+'. Confira a conexão e tente Enviar revisão novamente na mesma branch. Confira a lista antes de confirmar.') from e
    if estado['restantes'] or estado['reenvio']:
        try:marcador.unlink(missing_ok=True)
        except OSError:pass  # O servidor já recebeu o commit.
    return dict(link=REPO+'/tree/'+nome,commit=commit[:8],restantes=estado['restantes'])
