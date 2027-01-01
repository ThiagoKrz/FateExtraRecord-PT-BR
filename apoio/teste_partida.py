"""Testes locais sem escrever nos roteiros nem instalar o patch."""
import unittest
from revisao import compativel, estrutura, ler, referencias
from painel import estado

class Regras(unittest.TestCase):
    def test_planilha(self):
        from planilha import catalogo
        pontos, _, rows, _=estado()
        self.assertEqual(len(pontos),len(rows))
        arquivos=catalogo(pontos)
        for aba,quantidade,entradas in [('Demo',21,6914),('Compartilhados',89,7139),
                ('Imagens',30,454),('Pós-demo',114,31756)]:
            partes=[d for d in arquivos.values() if d['aba']==aba]
            self.assertEqual(len(partes),quantidade)
            self.assertEqual(sum(d['entradas'] for d in partes),entradas)
        self.assertEqual(arquivos['Textos/00-Prologo/Historia-01.txt']['linha'],9)
        self.assertTrue(all(r[11] for r in rows if r[12]))

    def test_reservas(self):
        from planilha import interpretar, MAPA
        inicio='\n'*7+',Capítulo,Trecho no GitHub,Responsável,Etapa,Entradas,PT-BR,Último ID revisado,Branch ou PR,Observações\n'
        linhas=[f",{d['area']},{d['trecho']},Teste,Livre,{d['entradas']},0,,," for d in MAPA.values() if d['aba']=='Demo']
        valores=interpretar('Demo',inicio+'\n'.join(reversed(linhas)))
        self.assertEqual(valores['Textos/00-Prologo/Historia-01.txt']['linha'],29)
        with self.assertRaises(ValueError):interpretar('Demo',inicio+'\n'.join(linhas[:-1]))
        with self.assertRaises(ValueError):interpretar('Demo',inicio+'\n'.join(linhas+[linhas[0]]))

    def test_quebras(self):
        key='EVENT_00_01_01_0030'
        self.assertTrue(compativel(key,'Uma linha\r\nou duas.',0,''))
        for text in ('a\nb\nc\nd','a\n\nb','a\n<keywait>b','a\n{Nome}'):
            self.assertFalse(compativel(key,text,0,''))
        self.assertFalse(compativel('SYS_MAP_0260','a\nb',0,''))
        self.assertFalse(compativel('SCENE_00_0010_0010','X',*estrutura('a<keywait>')))

    def test_concordancia_com_hakuno(self):
        import re
        pontos=ler()
        def variantes(chave):
            texto=pontos[chave][2]
            return [re.sub(r'<honorific m=([^<>]+?) f=([^<>]+)>',lambda m:m[i],texto)
                    for i in (1,2)]
        for chave,m,f in [
            ('BV_0040_05_0020','Mestre','Mestra'),
            ('BV_0050_05_0021','Mestre','Mestra'),
            ('EVENT_00_01_34_0020','lavo o rosto','bebo água'),
            ('EVENT_01_03_03_0030','Logo você','isso, Saber?!'),
            ('NPC_01_0325_0020_00','o Mestre sem memória','a Mestra sem memória'),
            ('SQ01_0050_0020','um Mestre fracote','uma Mestra fracota'),
            ('SERVANT_FAV_0001_0012_01','um pelo outro','uma pela outra'),
        ]:
            masc,fem=variantes(chave)
            self.assertIn(m,masc,chave)
            self.assertIn(f,fem,chave)
        for texto in variantes('SERVANT_FAV_0001_0012_01'):
            self.assertIn('<ruby=Mestre>meu amo</ruby>',texto)
        for texto in variantes('NPC_01_0325_0020_00'):
            self.assertIn('eu sou o Mestre com memória ruim',texto)
        self.assertEqual('Moratorium',pontos['BATTLE_BUFF_2430'][2])
        for i,simbolo in enumerate('αβγδεζηθικλμνξ',1):
            chave=f'ITEM_0003_{i:04d}'
            self.assertEqual('Chave Criptográfica '+simbolo,pontos[chave][2],chave)

    def test_seletores_adicionais(self):
        from revisao import TRATAMENTOS, SELETOR, erros_patch, simples
        pontos=ler()
        fonte=referencias(pontos)
        for k,extras in TRATAMENTOS.items():
            self.assertTrue(extras,k)
            en,pt=fonte[k]['en'],pontos[k][2]
            for tag in extras:
                self.assertRegex(tag,r'^<honorific m=[^<>]+ f=[^<>]+>$',k)
            self.assertTrue(compativel(k,pt,*estrutura(en)),k)
            self.assertTrue(compativel(k,pt+extras[0],*estrutura(en)),k)
            atual=list(SELETOR.finditer(pt))[-len(extras)]
            # Substitua o seletor por texto comum, sem deixar um destaque vazio.
            self.assertTrue(compativel(k,pt[:atual.start()]+'você'+pt[atual.end():],*estrutura(en)),k)
            editado=SELETOR.sub('<honorific m=um rapaz, aqui f=uma senhorita, aqui>',pt)
            self.assertTrue(compativel(k,editado,*estrutura(en)),k)
        k='EVENT_01_02_43_0082'
        pt,en=pontos[k][2],fonte[k]['en']
        original='<honorific m=Ele f=Ela>'
        self.assertIn('E o meu amo? '+original,pt)
        self.assertTrue(compativel(k,pt.replace(original,''),*estrutura(en)))
        self.assertEqual(erros_patch(lambda a,b: [] if estrutura(a)==estrutura(b) else ['tags'],k,en,pt.replace(original,'')),[])
        self.assertNotIn(k,TRATAMENTOS)
        extra=TRATAMENTOS['EVENT_01_02_40_0082'][0]
        self.assertFalse(compativel('SYS_MAP_0260',extra,0,''))
        verificar=lambda a,b: ['tags'] if estrutura(a)!=estrutura(b) else []
        self.assertEqual(erros_patch(verificar,k,en,pt),[])
        self.assertTrue(erros_patch(verificar,k,en,pt+'<keywait>'))
        self.assertIn('meu amo',simples(pt))

    def test_edicao_de_genero(self):
        from revisao import TRATAMENTOS, erros_patch, sem_tratamentos
        k='EVENT_00_04_55_0041'
        novo=('Vamos, <honorific m=Mestre f=Mestra>? Quando chegarmos ao local da fase principal, '
              'me conte com calma que tipo de <honorific m=rapaz você, o meu Mestre f=senhorita você, a minha Mestra> é.')
        verificar=lambda a,b: [] if estrutura(a)==estrutura(b) else ['tags']
        self.assertTrue(compativel(k,novo,0,''))
        self.assertEqual(erros_patch(verificar,k,'Come, Master.',novo),[])
        for invalido in ('<honorific m= f=Ela>','<honorific m=Ele f= >','<honorific f=Ela m=Ele>',
                         '<honorific m=Ele f=Ela f=Outra>', '<honorific m=Ele f=Ela 0=A>',
                         '<honorific m=Ele f=Ela','<honorific m=Ele f=E\nla>',
                         '<honorific m=<keywait> f=Ela>','<honorific m=%s f=Ela>',
                         '<honorific m=Ele f={nome}>','<honorific m=Ele f=Ela><keywait>'):
            proposta=novo.replace(TRATAMENTOS[k][0],invalido)
            self.assertFalse(compativel(k,proposta,0,''),invalido)
            self.assertTrue(erros_patch(verificar,k,'Come, Master.',proposta),invalido)
        misto='<honorific m=Ele mesmo f=Ela mesma> <honorific m=um f=uma> <honorific m=dele f=dela>'
        self.assertEqual(sem_tratamentos('EVENT_00_05_30_0040',misto),'x x x')
        self.assertIsNone(sem_tratamentos('EVENT_01_02_43_0082','<honorific m= f=Ela>'))

    def test_tamamo_dois_hakunos(self):
        from revisao import RUBI, sem_rubis
        pontos=ler()
        fontes=referencias(pontos)
        for k,fonte in fontes.items():
            pt=pontos[k][2]
            if not pt or 'ご主人様' not in fonte['jp']:
                continue
            self.assertNotIn('minha ama',pt.lower(),k)
            n=sum(b=='ご主人様' and ''.join(r.split())=='マスター'
                  for r,b in RUBI.findall(fonte['jp']))
            self.assertEqual(n,sum(r=='Mestre' and b.lower()=='meu amo'
                                   for r,b in RUBI.findall(pt)),k)
        invocacao=pontos['SCENE_00_0160_0102_02'][2]
        self.assertIn('<ruby=Mestre>meu amo</ruby>',invocacao)
        self.assertIsNotNone(sem_rubis('SCENE_00_0160_0102_02',invocacao.replace('Mestre','Mestra')))
        self.assertIn('meu amooo',pontos['BV_0330_05_0031'][2])
        self.assertIn('<honorific m=O Mestre f=A Mestra> aqui é você',pontos['EVENT_00_05_47_0012'][2])
        dupla=pontos['EVENT_00_04_55_0042'][2]
        self.assertIn('Vamos, <ruby=Mestre>meu amo</ruby>.',dupla)
        self.assertIn('esse meu amo',dupla)
        self.assertIn('amo o <ruby=Mestre>meu amo</ruby>',pontos['EVENT_00_05_78_0082_05'][2])

    def test_rubi_npc_no_painel(self):
        pontos,_,rows,_=estado()
        indice={r[0]:r for r in rows}
        k='NPC_00_0278_0020_112'
        linha=indice[k]
        self.assertIn('\r\n<ruby=Wizards>Magos</ruby>',linha[5])
        self.assertEqual(linha[5].count('\n'),2)
        self.assertIn(('Wizards','Magos'),linha[14]['pares'][0])
        self.assertIsInstance(linha[14]['instalado'],bool)
        self.assertIsInstance(linha[14]['interfaceRubis'],bool)
        self.assertEqual(len(indice['EVENT_00_01_16_0010_06']),14)
        self.assertFalse(any('C Magos (Wizards)' in t for _,_,t in pontos.values()))

    def test_rubis_record(self):
        from revisao import RUBI, mapa_rubis, pares_jp, sem_rubis, erros_patch
        pontos=ler()
        fontes=referencias(pontos)
        for k,esperados in mapa_rubis().items():
            pt=pontos[k][2]
            if pt:
                self.assertIsNotNone(sem_rubis(k,pt),k)
                if k=='EVENT_00_01_16_0010_06' and '<ruby=' not in pt:
                    self.assertIn('meus olhos nunca viram a luz.',pt)
                    self.assertIsNotNone(sem_rubis(k,pt.replace('a luz','o dia')))
                    self.assertIsNone(sem_rubis(k,'<ruby=>teste</ruby>'+pt))
                else:
                    self.assertEqual(len(RUBI.findall(pt)),len(esperados))
        for k,base,leitura in [
            ('EVENT_00_01_20_0010_08','Mago','Wizard'),
            ('EVENT_00_04_14_0060','Hacker de Primeira Classe','Wizard'),
            ('EVENT_00_01_20_0010_22','visão','luz'),
            ('EVENT_00_01_20_0010_23','visão','luz'),
            ('NPC_01_0549_0010','Maga','Wizard'),
            ('EVENT_00_05_68_0112','Mago','Wizard'),
        ]:
            pt=pontos[k][2]
            en=fontes[k]['en']
            tag=f'<ruby={leitura}>{base}</ruby>'
            self.assertIn(tag,pt)
            self.assertTrue(compativel(k,pt,*estrutura(en)))
            for variante in [tag+tag,base,'<ruby=outra leitura>outra base</ruby>']:
                self.assertTrue(compativel(k,pt.replace(tag,variante),*estrutura(en)),k)
            for invalido in [tag[:-1],tag+'<keywait>','<ruby= >base</ruby>','<ruby=voz> </ruby>',
                             '<ruby=a><ruby=b>c</ruby></ruby>', '<ruby=%s>base</ruby>']:
                self.assertFalse(compativel(k,pt.replace(tag,invalido),*estrutura(en)),k)
        self.assertFalse(compativel('SYS_MAP_0260','<ruby=Wizard>Mago</ruby>',0,''))
        self.assertFalse(list(pares_jp('<ruby=ウィザード>霊子ハッカー</ruby>')))
        k='EVENT_00_01_20_0010_22'
        pt=pontos[k][2]
        en=fontes[k]['en']
        verificar=lambda a,b: ['tags'] if estrutura(a)!=estrutura(b) else []
        self.assertEqual(erros_patch(verificar,k,en,pt),[])
        self.assertTrue(erros_patch(verificar,k,en,pt.split('<Voice=')[0]))
        self.assertNotIn('<ruby=',pontos['ITEM_0007_0021'][2])

    def test_leituras_por_contexto(self):
        from revisao import RUBI, sem_rubis
        pontos=ler()
        for k,pares in {
            'NPC_01_0377_0020':[('Wizard','Mago'),('Magus','Mago'),('Caster','Mago')],
            'EVENT_00_01_53_0080':[('Chappy','cachorro')],
            'EVENT_00_05_30_0100':[('SE.RA.PH','Mundo Virtual de Spiritrons')],
            'NPC_01_0418_0010':[('Moratorium','Período de preparação'),('Trigger Key','Chave Criptográfica')],
            'EVENT_01_01_36_0120':[('Primary Trigger','primeira Chave Criptográfica')],
            'EVENT_01_02_30_0130':[('Secondary Trigger','segunda Chave Criptográfica')],
            'BATTLE_COMMAND_0090':[('Unlimited Blade Works','Criação Infinita de Espadas')],
            'BATTLE_COMMAND_0752':[('Gáe Bolg','Lança Farpada que Perfura com a Morte')],
            'CV_16_0099_2050':[('Rho Aias','Sete Anéis que Embalam os Céus Ardentes')],
        }.items():
            pt=pontos[k][2]
            self.assertEqual(RUBI.findall(pt),pares,k)
            self.assertIsNotNone(sem_rubis(k,pt),k)
            self.assertIsNone(sem_rubis(k,pt.replace('</ruby>','',1)),k)
        for k,original,alternativa in [
            ('EVENT_01_01_36_0120','Primary Trigger','Secondary Trigger'),
            ('EVENT_00_05_30_0100','Mundo Virtual','mundo virtual'),
            ('NPC_01_0418_0010','Moratorium','Moratória'),
            ('CV_16_0099_2050','Rho Aias','Rho Seven Aias'),
        ]:
            self.assertIsNotNone(sem_rubis(k,pontos[k][2].replace(original,alternativa)),k)
        self.assertIn('Mundo Virtual de Spiritrons',pontos['MINIGAME_TEXT_0001'][2])
        self.assertNotIn('<ruby=',pontos['MINIGAME_TEXT_0001'][2])

    def test_spiritrons_e_seletores(self):
        from revisao import sem_rubis
        termo='Mundo Virtual de Spiritrons'
        for k in ('EVENT_04_05_53_0010_170','EVENT_04_15_58_0070'):
            self.assertEqual(sem_rubis(k,f'<ruby=SE.RA.PH>{termo}</ruby>'),termo)
            self.assertEqual(sem_rubis(k,termo),termo)
        self.assertEqual(sem_rubis('MINIGAME_TEXT_0001',termo.lower()),termo.lower())
        self.assertEqual(sem_rubis('EVENT_06_05_32_0040_152','<ruby=Wizard>Mago</ruby>'),'Mago')
        seletor='<honorific m=meu amo f=minha ama>'
        self.assertIsNone(sem_rubis('EVENT_00_05_78_0082_05',
            f'<ruby=batalha>Guerra do Santo Graal</ruby> <ruby=Mestre>{seletor}</ruby>'))

    def test_tratamento(self):
        pontos=ler()
        for key,pair in referencias(pontos).items():
            path,_,text=pontos[key]
            if text and 'Pos-demo' not in path and 'タイガ' in pair['jp']:
                self.assertIn('Tigresa',text,key)
        self.assertEqual(pontos['CHARA_NAME_0620'][2],'Fujimura Taiga')
        self.assertIn('Matou-kun',pontos['EVENT_00_01_33_0080'][2])
        self.assertNotIn('Tigresa',pontos['AV_0410_11_0010_03'][2])

if __name__=='__main__':unittest.main()
