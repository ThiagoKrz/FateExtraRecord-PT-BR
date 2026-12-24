"""Testes isolados. Não acessam a Steam, a rede nem a conta do GitHub."""
from pathlib import Path
from tempfile import TemporaryDirectory
import io, shutil, unittest, zipfile
from unittest.mock import patch as substituir
import envio, ocr, patch


class TesteLocal(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()

    def trocar(self,mod,**campos):
        mock=substituir.multiple(mod,**campos)
        mock.start()
        self.addCleanup(mock.stop)

    def test_painel_em_duas_janelas(self):
        import painel
        self.trocar(painel,LOCAL=self.root)
        with patch.bloquear(self.root/'painel.lock','ocupado'):
            with self.assertRaisesRegex(ValueError,'Outra janela'),painel.operacao():pass
        with painel.operacao():pass
        with substituir.object(painel,'VERSAO',()), self.assertRaisesRegex(ValueError,'atualizado'), painel.operacao():pass

    def test_salvar_seletores_editados(self):
        import painel
        k='EVENT_00_04_55_0041'
        rel='fala.txt'
        antes='Vamos, <honorific m=Mestre f=Mestra>? Quem é <honorific m=o meu Mestre f=a minha Mestra>?'
        depois='Vamos, <honorific m=Mestre f=Mestra>? Que tipo de <honorific m=rapaz você, o meu Mestre f=senhorita você, a minha Mestra> é?'
        linha=lambda t:(k+' = '+t+'\r\n').encode('utf-8-sig')
        arquivo=self.root/rel
        arquivo.write_bytes(linha(antes))
        with substituir.multiple(painel,create=True,ROOT=self.root,LOCAL=self.root/'.local',
                pontos={k:(rel,1,antes)},meta={k:[1,0,'']},indice={k:[None]*6}):
            self.assertEqual(painel.salvar(k,antes,depois),depois)
            self.assertEqual(arquivo.read_bytes(),linha(depois))
            with self.assertRaises(ValueError):
                painel.salvar(k,depois,depois.replace(' f=Mestra',''))
            self.assertEqual(arquivo.read_bytes(),linha(depois))
            self.assertEqual(painel.salvar(k,depois,antes),antes)

    def test_fala_com_cor_rubi_e_genero_livres(self):
        import painel, revisao
        k='EVENT_01_01_31_0050'
        cor='<color=BLUE>Shinji</color>'
        genero='<honorific m=amigo f=amiga>'
        rubi='<ruby=sentindo>Shinjindo</ruby>'
        en='Two lines\r\n'+cor+'!'
        antes='Duas linhas\r\n'+cor+'!'
        proposta=f'Como está se {cor}ndo? Diga com {cor}eridade!'
        rel='fala.txt'
        arq=self.root/rel
        def linha(t):
            return (k+' = '+revisao.mostrar(t)+'\r\n').encode('utf-8-sig')
        def verificar(a,b):
            n,t=revisao.estrutura(a)
            m,u=revisao.estrutura(b)
            return (['tags'] if t!=u else [])+(['quebras'] if n!=m else [])
        arq.write_bytes(linha(antes))
        quebras,tags=revisao.estrutura(en)
        self.assertTrue(revisao.flexivel(k,tags,quebras))
        with substituir.multiple(painel,create=True,ROOT=self.root,LOCAL=self.root/'.local',
                pontos={k:(rel,1,antes)},meta={k:[1,quebras,tags]},indice={k:[None]*6}):
            for novo in (proposta,f'Oi, {genero}!\r\n<color=BLUE>{rubi}</color>\r\n{genero}!',
                         'Sem destaque nem gênero.',antes):
                self.assertEqual(painel.salvar(k,antes,novo),novo)
                self.assertEqual(arq.read_bytes(),linha(novo))
                self.assertEqual(revisao.erros_patch(verificar,k,en,novo),[])
                antes=novo
            for ruim in ('<color=BLUE>oi','</color>','<color=BLUE></color>',
                         '<color=FAKE>oi</color>', '<color=BLUE>'+cor+'</color>',
                         '<keywait>', '{Nome}', '<Voice=X>', '<ruby=oi>oi',
                         '<ruby=oi>'+genero+'</ruby>', '<honorific m='+rubi+' f=ela>',
                         '<honorific m=ele>', 'a\nb\nc\nd'):
                with self.subTest(ruim=ruim):
                    with self.assertRaises(ValueError):painel.salvar(k,antes,ruim)
                    self.assertEqual(arq.read_bytes(),linha(antes))
                    self.assertTrue(revisao.erros_patch(verificar,k,en,ruim))

    def test_recorte(self):
        for buf in [b'',b'GIF',b'\x89PNG\r\n\x1a\n'+b'\xff'*16]:
            with self.assertRaises(ValueError):ocr.reconhecer(buf,'pt')

    def test_pasta(self):
        with self.assertRaises(ValueError):patch.validar(self.root)

    def test_migracao_base(self):
        destino=self.root/patch.NOME
        cache=self.root/'cache'
        cache.mkdir()
        repak=cache/'repak.exe'
        repak.write_bytes(b'ferramenta')
        antiga=b'base antiga'
        nova=b'base atual'
        destino.write_bytes(antiga)
        anterior=cache/f'base-{patch.sha(antiga)[:8]}.pak'
        anterior.write_bytes(antiga)
        self.trocar(patch,CACHE=cache,PUBLICO=patch.sha(nova),FERRAMENTA=patch.hash_arquivo(repak))
        pacote=io.BytesIO()
        with zipfile.ZipFile(pacote,'w') as z:
            z.writestr(patch.NOME,nova)
            z.writestr('LEIA-ME.txt','instruções')
        recurso=pacote.getvalue()
        with substituir.object(patch,'baixar',return_value=recurso) as baixar:
            _,base=patch.ferramentas(destino)
            self.assertEqual(base.read_bytes(),nova)
            self.assertEqual(anterior.read_bytes(),antiga)
            self.assertEqual(destino.read_bytes(),antiga)
            patch.ferramentas(destino)
            base.unlink()
            destino.write_bytes(nova)
            patch.ferramentas(destino)
            baixar.assert_called_once_with(patch.URL_BASE,32_000_000,patch.ZIP_BASE)
            self.assertEqual(base.read_bytes(),nova)
            base.unlink()
            destino.unlink()
            baixar.return_value=b'ZIP danificado'
            with self.assertRaises(ValueError):patch.ferramentas(destino)
            self.assertFalse(base.exists())

    def test_interface_de_rubis(self):
        self.assertEqual(len(patch.INTERFACE_RUBIS),6)
        self.assertEqual({Path(k).stem for k in patch.INTERFACE_RUBIS},
                         {'WBP_HXCutScene_MessageWindow','WBP_Log_Entry_Item','WBP_Log_Entry_Item_ListView'})
        item=self.root/'item.uexp'
        self.trocar(patch,INTERFACE_RUBIS={item.name:patch.sha(b'valido')})
        with self.assertRaises(ValueError):patch.verificar_rubis(self.root)
        item.write_bytes(b'valido')
        patch.verificar_rubis(self.root)
        item.write_bytes(b'alterado')
        with self.assertRaises(ValueError):patch.verificar_rubis(self.root)

    def test_instalacao(self):
        destino=self.root/patch.NOME
        base=b'PT-BR'
        self.trocar(patch,CACHE=self.root/'cache',PUBLICO=patch.sha(base),
                    validar=lambda _:destino, jogo_fechado=lambda:None,
                    ler=lambda:{},compilar=lambda *_:b'teste')
        def rodar(acao='instalar'):return patch.aplicar(acao,str(self.root),{})
        with self.subTest('gravação'):
            patch.trocar(destino,None,base)
            with self.assertRaises(ValueError):patch.trocar(destino,'hash errado',b'novo')
            self.assertEqual(destino.read_bytes(),base)
        if patch.os.name!='nt':return
        rodar()
        self.assertEqual(destino.read_bytes(),b'teste')
        self.assertIn('já está instalada',rodar())
        rodar('restaurar')
        self.assertEqual(destino.read_bytes(),base)
        destino.write_bytes(b'outro')
        with self.assertRaises(ValueError):rodar()
        self.assertEqual(destino.read_bytes(),b'outro')
        destino.unlink()
        rodar()
        rodar('restaurar')
        self.assertFalse(destino.exists())

    def preparar_demo(self):
        destino=self.root/patch.NOME
        destino.write_bytes(b'base')
        self.trocar(patch,CACHE=self.root/'cache',PUBLICO=patch.sha(b'base'),
                    validar=lambda _:destino,jogo_fechado=lambda:None,
                    ler=lambda:{},compilar=lambda *_:b'teste')
        return destino,lambda acao='instalar':patch.aplicar(acao,str(self.root),{})

    @unittest.skipUnless(patch.os.name=='nt','Instalação Windows')
    def test_bloqueio_outro_painel(self):
        destino,rodar=self.preparar_demo()
        with patch.lock_de_instalacao(), self.assertRaisesRegex(ValueError,'Outro painel'):
            rodar()
        self.assertEqual(destino.read_bytes(),b'base')
        rodar()
        self.assertEqual(destino.read_bytes(),b'teste')

    @unittest.skipUnless(patch.os.name=='nt','Instalação Windows')
    def test_falha_do_historico(self):
        destino,rodar=self.preparar_demo()
        registro=patch.historico(destino)
        original=patch.salvar
        def falha(path,data,**kw):
            if path==registro:raise OSError('sem espaço')
            original(path,data,**kw)
        with substituir.object(patch,'salvar',falha), self.assertRaises(OSError):
            rodar()
        self.assertEqual(destino.read_bytes(),b'base')
        self.assertFalse(registro.exists())
        rodar()
        with substituir.object(patch,'salvar',falha), self.assertRaises(OSError):
            rodar('restaurar')
        self.assertEqual(destino.read_bytes(),b'teste')
        self.assertEqual(patch.ler_registro(registro)['atual'],patch.hash_arquivo(destino))
        rodar('restaurar')
        self.assertEqual(destino.read_bytes(),b'base')
        destino.unlink()
        rodar()
        with substituir.object(patch,'salvar',falha), self.assertRaises(OSError):
            rodar('restaurar')
        self.assertEqual(destino.read_bytes(),b'teste')
        rodar('restaurar')
        self.assertFalse(destino.exists())

    @unittest.skipUnless(patch.os.name=='nt','Instalação Windows')
    def test_patch_durante_compilacao(self):
        destino,rodar=self.preparar_demo()
        with substituir.object(patch,'jogo_fechado',side_effect=[None,ValueError('Feche a demo')]), self.assertRaisesRegex(ValueError,'Feche a demo'):
            rodar()
        with substituir.object(patch,'ler',side_effect=[{},dict(novo=1)]), self.assertRaisesRegex(ValueError,'edições'):
            rodar()
        self.assertEqual(destino.read_bytes(),b'base')
        def externa(*args):
            destino.write_bytes(b'externo')
            return b'base'
        with substituir.object(patch,'compilar',externa), self.assertRaisesRegex(ValueError,'patch mudou'):
            rodar()
        self.assertEqual(destino.read_bytes(),b'externo')

    @unittest.skipUnless(patch.os.name=='nt','Instalação Windows')
    def test_registro_e_backup_invalidos(self):
        destino,rodar=self.preparar_demo()
        rodar()
        registro=patch.historico(destino)
        arquivo=patch.CACHE/'backups'/(patch.PUBLICO+'.bak')
        arquivo.write_bytes(b'corrompido')
        with self.assertRaisesRegex(ValueError,'Backup'):rodar('restaurar')
        for invalido in ('[','[]','{"gerados": null}','{"anterior": false}','{"base": []}'):
            registro.write_text(invalido,'utf8')
            with self.assertRaisesRegex(ValueError,'Histórico'):rodar()
            self.assertEqual(patch.textos_instalados(str(self.root)),{})
        self.assertEqual(destino.read_bytes(),b'teste')

    def repositorio_ph(self):
        repo=self.root/'equipe'
        repo.mkdir()
        remoto=(self.root/'remoto.git').as_posix()
        caminhos=['Textos/Prólogo.txt','Imagens/Faixa.txt']
        def pontos():
            return {path:(path,1,(repo/path).read_text('utf8')) for path in caminhos}
        self.trocar(envio,ROOT=repo,ler=pontos,referencias=lambda _:None,ORIGENS={remoto})
        git=envio.git
        git('init','-b','main')
        git('init','--bare','-b','main',remoto)
        git('config','user.name','Teste local')
        git('config','user.email','teste@example.invalid')
        git('config','commit.gpgsign','false')
        git('remote','add','origin',remoto)
        for path in caminhos+['painel.py']:
            (repo/path).parent.mkdir(exist_ok=True)
            (repo/path).write_text('base',encoding='utf8')
        git('add','.')
        git('commit','-m','base')
        git('push','-u','origin','main')
        git('switch','-c','revisao/PH')
        return repo,git,pontos,*caminhos

    @unittest.skipUnless(shutil.which('git'),'Git indisponível')
    def test_preview_pendentes_e_reversao(self):
        repo,git,pontos,fala,faixa=self.repositorio_ph()
        (repo/fala).write_text('primeira',encoding='utf8')
        git('commit','-am','publicado')
        git('push','-u','origin','revisao/PH')
        with self.assertRaisesRegex(ValueError,'Não há alterações'):
            envio.verificar(pontos())
        (repo/faixa).write_text('segunda',encoding='utf8')
        self.assertEqual(envio.verificar(pontos())['arquivos'],[faixa])
        (repo/fala).write_text('base',encoding='utf8')
        git('commit','-m','reverte','--',fala)
        self.assertEqual(envio.verificar(pontos())['arquivos'],sorted([fala,faixa]))

    @unittest.skipUnless(shutil.which('git'),'Git indisponível')
    def test_remota_avancou_durante_previa(self):
        repo,git,pontos,fala,faixa=self.repositorio_ph()
        git('push','-u','origin','revisao/PH')
        (repo/fala).write_text('rascunho',encoding='utf8')
        git('add',fala)
        pedido=envio.verificar(pontos())
        arvore=git('show','-s','--format=%T','HEAD')
        outro=git('commit-tree',arvore,'-p','HEAD','-m','outro computador')
        git('push','origin',outro+':refs/heads/revisao/PH')
        with self.assertRaisesRegex(ValueError,'Pull'):
            envio.enviar(pontos(),pedido)
        self.assertEqual(git('rev-parse','HEAD'),pedido['head'])
        self.assertEqual(envio.preparados(),{fala})
        self.assertEqual((repo/fala).read_text('utf8'),'rascunho')

    @unittest.skipUnless(shutil.which('git'),'Git indisponível')
    def test_envio_interrompido(self):
        repo,git,pontos,fala,faixa=self.repositorio_ph()
        (repo/fala).write_text('rascunho',encoding='utf8')
        git('add',fala)
        (repo/faixa).write_text('não enviar',encoding='utf8')
        pedido=envio.verificar(pontos())
        def falhar(*args):
            if args[0]=='push':raise ValueError('sem rede')
            return git(*args)
        with substituir.object(envio,'git',falhar), self.assertRaisesRegex(ValueError,'commit está salvo'):
            envio.enviar(pontos(),pedido)
        commit=git('rev-parse','HEAD')
        self.assertEqual(git('show','HEAD:'+fala),'rascunho')
        def desconectar(*args):
            valor=git(*args)
            if args[0]=='push':raise ValueError('conexão caiu após o envio')
            return valor
        reenvio=envio.verificar(pontos())
        self.assertTrue(reenvio['reenvio'])
        self.assertEqual(reenvio['arquivos'],[fala])
        self.assertEqual(reenvio['restantes'],[faixa])
        with substituir.object(envio,'git',desconectar):
            envio.enviar(pontos(),reenvio)
        self.assertEqual(git('show','origin/revisao/PH:'+faixa),'base')
        self.assertEqual((repo/faixa).read_text('utf8'),'não enviar')
        self.assertEqual(envio.verificar(pontos())['novos'],[faixa])
        self.assertEqual(git('rev-parse','HEAD'),commit)
        self.assertEqual(envio.remoto('revisao/PH'),commit)

    @unittest.skipUnless(shutil.which('git'),'Git indisponível')
    def test_atualizacao_com_painel_desatualizado(self):
        repo,git,pontos,fala,faixa=self.repositorio_ph()
        antigo=pontos()
        (repo/fala).write_text('editado no VS Code',encoding='utf8')
        with self.assertRaisesRegex(ValueError,'fora do painel'):
            envio.atualizar(antigo)
        self.assertFalse(envio.atualizar(pontos())['mudou'])
        self.assertEqual((repo/fala).read_text('utf8'),'editado no VS Code')
        git('switch','main')
        git('commit','-am','local na main')
        with self.assertRaisesRegex(ValueError,'commits locais'):
            envio.atualizar(pontos())

    @unittest.skipUnless(shutil.which('git'),'Git indisponível')
    def test_envio_selecao_vscode(self):
        repo,git,pontos,fala,faixa=self.repositorio_ph()
        (repo/fala).write_text('revisão',encoding='utf8')
        (repo/faixa).write_text('rascunho',encoding='utf8')
        git('add',fala)
        (repo/fala).write_text('mais uma mudança',encoding='utf8')
        with self.assertRaisesRegex(ValueError,'duas versões'):
            envio.verificar(pontos())
        self.assertEqual(git('show',':'+fala),'revisão')
        git('add',fala)
        (repo/'painel.py').write_text('fora',encoding='utf8')
        git('add','painel.py')
        with self.assertRaisesRegex(ValueError,'painel.py'):
            envio.verificar(pontos())
        git('restore','--staged','--worktree','painel.py')
        estado=envio.verificar(pontos())
        self.assertEqual(estado['arquivos'],[fala])
        self.assertEqual(estado['restantes'],[faixa])
        envio.enviar(pontos(),estado)
        self.assertEqual(git('show','origin/revisao/PH:'+fala),'mais uma mudança')
        self.assertEqual(git('show','origin/revisao/PH:'+faixa),'base')
        self.assertEqual((repo/faixa).read_text('utf8'),'rascunho')
        self.assertEqual(envio.diff(),{faixa})

    @unittest.skipUnless(shutil.which('git'),'Git indisponível')
    def test_envio_merge_ph(self):
        repo,git,pontos,fala,faixa=self.repositorio_ph()
        (repo/fala).write_text('revisão',encoding='utf8')
        git('commit','-am','fala')
        git('switch','main')
        (repo/'painel.py').write_text('atualização',encoding='utf8')
        git('commit','-am','painel')
        git('push','origin','main')
        git('switch','revisao/PH')
        git('merge','--no-commit','origin/main')
        with self.assertRaisesRegex(ValueError,'mesclagem em andamento'):
            envio.verificar(pontos())
        self.assertEqual(envio.preparados(),{'painel.py'})
        (repo/faixa).write_text('nova revisão',encoding='utf8')
        git('commit','-am','atualiza com a main e revisa')
        self.assertEqual(envio.verificar(pontos())['arquivos'],sorted([fala,faixa]))
        (repo/'painel.py').write_text('fora do escopo',encoding='utf8')
        git('commit','-a','--amend','--no-edit')
        with self.assertRaisesRegex(ValueError,'fora da revisão'):
            envio.verificar(pontos())

    @unittest.skipUnless(shutil.which('git'),'Git indisponível')
    def test_atualizar_main(self):
        repo=self.root/'equipe'
        repo.mkdir()
        remoto=(self.root/'remoto.git').as_posix()
        path='Textos/Fala.txt'
        fala=repo/path
        fala.parent.mkdir()
        pontos=lambda:{'ID':(path,1,fala.read_text('utf8'))}
        self.trocar(envio,ROOT=repo,ler=pontos,referencias=lambda _:None,ORIGENS={remoto})
        git=envio.git
        git('init','-b','main')
        git('init','--bare','-b','main',remoto)
        git('config','user.name','Teste local')
        git('config','user.email','teste@example.invalid')
        git('config','commit.gpgsign','false')
        git('remote','add','origin',remoto)
        def gravar(arquivo,valor):
            arquivo.write_text(valor,encoding='utf8')
            git('add',arquivo.relative_to(repo).as_posix())
            git('commit','-m',valor)
        gravar(fala,'primeira')
        git('push','-u','origin','main')
        branch='revisao/PH'
        git('branch',branch)
        gravar(repo/'painel','novo painel')
        git('push','origin','main')
        git('switch',branch)
        fala.write_text('texto salvo',encoding='utf8')
        self.assertTrue(envio.atualizar(pontos())['mudou'])
        self.assertEqual(fala.read_text('utf8'),'texto salvo')
        self.assertEqual(git('branch','--show-current'),branch)
        self.assertEqual(git('rev-parse','HEAD'),git('rev-parse','origin/main'))
        self.assertFalse(envio.atualizar(pontos())['mudou'])
        gravar(fala,'revisão local')
        git('switch','main')
        gravar(repo/'painel','outra atualização')
        git('push','origin','main')
        git('switch',branch)
        self.assertTrue(envio.atualizar(pontos())['mudou'])
        self.assertEqual(envio.verificar(pontos())['arquivos'],[path])
        self.assertEqual(git('ls-remote','--heads','origin','refs/heads/'+branch),'')
        git('switch','main')
        gravar(fala,'versão da equipe')
        git('push','origin','main')
        git('switch',branch)
        head=git('rev-parse','HEAD')
        with self.assertRaisesRegex(ValueError,'conflitos'):
            envio.atualizar(pontos())
        self.assertEqual(git('rev-parse','HEAD'),head)
        self.assertEqual(git('status','--porcelain'),'')
        self.assertEqual(fala.read_text('utf8'),'revisão local')
        git('switch','-c','revisao/outra','main~1')
        fala.write_text('rascunho',encoding='utf8')
        with self.assertRaisesRegex(ValueError,'também mudou'):
            envio.atualizar(pontos())
        self.assertEqual(fala.read_text('utf8'),'rascunho')
        git('add',path)
        with self.assertRaisesRegex(ValueError,'preparados'):
            envio.atualizar(pontos())
        git('remote','set-url','origin','https://example.invalid/fork')
        with self.assertRaisesRegex(ValueError,'oficial'):
            envio.atualizar(pontos())

    @unittest.skipUnless(shutil.which('git'),'Git indisponível')
    def test_envio(self):
        repo=self.root/'equipe'
        repo.mkdir()
        remoto=self.root/'remoto.git'
        path='Textos/Prólogo.txt'
        p=repo/path
        p.parent.mkdir()
        pontos=lambda:{'ID':(path,1,p.read_text('utf8'))}
        self.trocar(envio,ROOT=repo,ler=pontos,referencias=lambda _:None,ORIGENS={remoto.as_posix()})
        git=envio.git
        git('init','-b','main')
        git('init','--bare','-b','main',remoto.as_posix())
        git('config','user.name','Teste local')
        git('config','user.email','teste@example.invalid')
        git('config','commit.gpgsign','false')
        git('remote','add','origin',remoto.as_posix())
        self.assertEqual(git('remote','get-url','--push','origin'),remoto.as_posix())
        p.write_text('base',encoding='utf8')
        git('add',path)
        git('commit','-m','base')
        git('push','-u','origin','main')
        base=git('rev-parse','HEAD')
        for frase in ('primeira','segunda'):
            p.write_text(frase,encoding='utf8')
            git('add',path)
            pronto=envio.verificar(pontos())
            self.assertEqual(pronto['preparados'],[path])
            if frase=='primeira':
                git('restore','--staged',path)
                with self.assertRaisesRegex(ValueError,'lista novamente'):
                    envio.enviar(pontos(),dict(branch='revisao/trecho',assinatura=pronto['assinatura']))
            estado=envio.verificar(pontos())
            self.assertEqual(estado['arquivos'],[path])
            pedido=dict(branch='revisao/trecho',assinatura='antiga')
            with self.assertRaises(ValueError):envio.enviar(pontos(),pedido)
            pedido['assinatura']=estado['assinatura']
            envio.enviar(pontos(),pedido)
            self.assertEqual(git('rev-parse','HEAD'),git('rev-parse','origin/revisao/trecho'))
            self.assertEqual(git('rev-parse','origin/main'),base)
            self.assertEqual(git('status','--porcelain'),'')
        (repo/'outro').write_bytes(b'teste')
        git('add','outro')
        git('commit','-m','fora do escopo')
        with self.assertRaises(ValueError):envio.verificar(pontos())


if __name__=='__main__':unittest.main()
