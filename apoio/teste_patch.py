"""Testes isolados. Não acessam a Steam, a rede nem a conta do GitHub."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil, unittest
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

    def test_recorte(self):
        for buf in [b'',b'GIF',b'\x89PNG\r\n\x1a\n'+b'\xff'*16]:
            with self.assertRaises(ValueError):ocr.reconhecer(buf,'pt')

    def test_pasta(self):
        with self.assertRaises(ValueError):patch.validar(self.root)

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
            with self.assertRaises(ValueError):envio.verificar(pontos())
            git('restore','--staged',path)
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
