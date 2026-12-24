# Revisão durante a partida

Abra **Abrir painel.cmd** ou use **Ctrl+Shift+B** no VS Code. Deixe o terminal aberto. Escolha **Flutuar** no Chrome ou Edge compatível. O editor acompanha você em uma janela independente. Para jogar em tela cheia exclusiva, prefira janela sem bordas ou segundo monitor. Em outros navegadores use **⋯ → Em partida** e encaixe a janela com Win + seta.

## Onde fica cada coisa

- **Fala** reúne JP, EN e PT-BR. A prévia logo abaixo do PT-BR acompanha a digitação. Quando houver várias páginas, troque de página ali mesmo. Clique em JP ou EN para recolher a referência. Em janelas baixas o inglês começa recolhido. Em alturas menores que 465 px o japonês também começa recolhido.
- **Contexto** mostra até duas falas de cada lado. Clique no número da linha para editá-la. Abra JP em cada fala para ler o original.
- **Prévia** mostra as medidas e permite ajustar a simulação. O indicador junto ao texto em português também abre essa aba.
- **Detalhes** reúne ID, caminho no VS Code, link da planilha, responsável e ações da cena. A leitura automática aguarda o retorno à aba Fala.
- A lupa abre a busca na janela pequena. **Filtros** mostra os controles de equipe, trecho e cena. O marcador fica junto às setas. O botão de janela alterna entre flutuar e voltar. O menu **⋯** reúne patch, envio e tema.

## Acompanhar a fala automaticamente

1. No Chrome ou Edge para Windows, clique em **Ler falas** e selecione **apenas a janela da demo**, sem áudio. Comece a leitura antes de flutuar. O navegador solicita autorização a cada sessão. O recorte segue para o OCR do Windows em localhost e fica em memória. O painel não grava capturas, não transmite a imagem pela internet e não lê a memória do jogo.
2. Deixe a fala terminar de aparecer e volte o foco para o jogo. O painel procura nos textos de todas as abas, inclusive nas frases que o jogo reutiliza de outros capítulos. Duas leituras seguidas com uma correspondência clara abrem o ID e a cena. Confira sempre a variante. O reconhecimento pode errar.
3. Use **Área da fala** para ver o trecho lido e as sugestões, desenhar a caixa na prévia ou escolher tela inteira. A seleção inicial usa a parte inferior da janela. Para japonês, escolha **JP** e tenha o OCR japonês instalado no Windows. PT-BR e EN usam o leitor de português ou inglês disponível. Confira os pacotes de idioma do Windows se o leitor falhar.
4. Para frases repetidas, curtas ou incompletas, escolha uma sugestão ou use **Buscar**. **Pausar** mantém a janela compartilhada. **Parar** encerra a captura. A edição não salva suspende a leitura. Para ficar em um trecho após salvar, pause ou desmarque a abertura automática.

## Escolher o modo de navegação

O seletor acima do JP troca de modo e vale também na janela flutuante. A fala aberta continua a mesma. O navegador guarda o modo, a rota e o último ponto da história.

- **Por arquivo** é o padrão. As setas percorrem as linhas do arquivo.
- **História** segue os eventos na ordem do jogo e passa de um arquivo para outro. Em **Rota**, escolha Saber, Archer ou Caster e Rin ou Rani. Também dá para ir direto a um capítulo ou a uma cena.

Na prévia, uma fala exclusiva usa o Servo da cena. Nas falas compartilhadas, **História** segue a rota ativa. Fora da sequência, inclusive em **Por arquivo**, use o seletor ao lado de **Prévia** para comparar os Servos disponíveis. Essa escolha não altera a rota nem o texto. Em **Ajustar caixa, nome e variantes**, a opção de gênero continua controlando Hakuno separadamente.

Nas escolhas, clique em uma resposta para seguir só aquele ramo. Clique de novo para mostrar todos. Sem resposta marcada, os ramos aparecem em sequência.

**Ler falas** funciona nos dois modos. Em **História**, uma fala repetida abre na ocorrência da rota mais próxima do ponto atual. Se a fala só existir em outra rota, o painel troca a rota e avisa. NPCs, combate e menus ficam fora da sequência. Clique em **Voltar à história** para retomar o ponto.

A ordem vem das tabelas de eventos da demo 26911277. Algumas cenas não têm posição confirmada e ficam no fim da lista de cenas do capítulo. Os capítulos posteriores à demo ainda não foram conferidos em jogo.

## Revisar com contexto

1. Clique em **Buscar**. Escolha a aba, o capítulo ou a área e o trecho. A busca começa em **Todas as abas**. Depois de seguir uma cena ou reconhecer uma fala na tela, digitar outra busca volta a pesquisar em todas as abas. Os filtros que você escolher manualmente continuam valendo. Para remover os filtros de trecho e capítulo, use **Buscar em tudo**. Escolha a ocorrência pelo arquivo, cena e variante. Compare JP, EN e PT-BR.
2. Use **Seguir cena** para sair da busca textual e reunir as entradas daquela cena no arquivo. As setas junto ao contador e Alt + PageUp/PageDown percorrem o arquivo inteiro. As setas de **Detalhes** e Alt + ↑/↓ percorrem os resultados filtrados. Atalhos exigem foco no painel. A ordem do arquivo pode intercalar escolhas e variantes. Confirme o ramo na partida.
3. Em **Contexto**, veja até duas linhas de cada lado em JP e PT. Confira se o jogador já viu o objeto e se sabe a quem pertence. Na primeira menção pode ser “uma garrafa”. Depois, “a garrafa” ou “ela”. Só use “a garrafa do Cão” se a cena já estabeleceu o dono e a distinção importa. Se alguém apontar para algo ainda escondido, preserve a dúvida. O filtro **Retomadas e posse** é uma triagem de termos, não uma lista de erros.
4. Compare o tom com a voz japonesa. Para opções, leia a resposta seguinte do Servo e teste as duas variantes do protagonista. O filtro de escolhas usa o comando do roteiro. O filtro de tratamento sinaliza possíveis casos de 君 e くん. 君 também pode ser pronome. Em Record, タイガ e タイガー como apelido da professora dão Tigresa. 藤村大河 é Fujimura Taiga. 先生 após o nome pede -sensei. O texto japonês mostra a leitura sobre os kanji. Abra **Ver as marcações do JP** para conferir o original quando houver ruby.
5. Edite e salve com **Ctrl+S**. Em **livre**, use até três linhas de texto em falas simples marcadas pelo painel. Nas demais, mantenha a contagem. Algumas falas oferecem uma alternativa de quebras já conferida. Mantenha pausas, páginas, comandos e variáveis. “Margem < 10%” é informativo. A prévia estima a largura. A fonte pode diferir. Teste nomes longos e anexe print de qualquer corte.
6. **Marcar ponto** registra uma fala neste navegador. **⋯ → Retomar marcador** volta à cena. O marcador não salva a edição. **Copiar relato** prepara ID, arquivo, contexto, JP, EN, PT e medidas. Complete com o nome do instalador, protagonista, Servo e print antes de compartilhar.
7. Salvar modifica o arquivo da sua branch. O jogo continua com o patch instalado até recompilar e reinstalar com o jogo fechado. Reinicie o painel depois de trocar de branch ou receber arquivos pelo Git.

## Testar a tradução na Steam

1. Salve e feche o jogo. Clique em **⋯ → Patch de teste**. Confira a pasta detectada ou cole o caminho da pasta que contém Record.exe. A montagem exige a demo Steam de Windows x64, aplicativo 4379410, build 26911277.
2. Clique em **Recompilar e instalar** e confirme. Na primeira vez o painel baixa o repak 0.2.3 do GitHub e aproveita o pacote público 7ab15a4d de 23/12 instalado ou baixa o ZIP manual do Fate Café e extrai a base verificada. Quem já usa o painel deve atualizar a branch com a main e reabrir o painel. As versões anteriores 0c0b95b4, bb8f6bcb, f21c08d2, 3d770b51 e 56fa2a55 são reconhecidas e podem ser restauradas após o teste. O painel confere o SHA-256 dos downloads. Ferramentas e backups ficam em `%LOCALAPPDATA%\FateCafe\RecordDemo\Revisao`.
3. O painel valida os arquivos salvos, substitui a tabela em inglês, preserva o inglês nas entradas vazias e confere o pacote reaberto. O teste usa as imagens publicadas. Se houver rótulos de imagem alterados, envie-os para renderização pela equipe. Alterações de arte bloqueiam a montagem local.
4. Após a confirmação, abra a demo em inglês. **Comparar com o patch** usa a versão instalada reconhecida. Se encontrar um erro, copie o relato e registre a versão indicada. Testar não envia conteúdo ao GitHub ou ao site.
5. Para desfazer a última instalação do painel, feche a demo e use **Restaurar anterior**. Se não havia patch, o painel remove sua própria instalação. Só o arquivo `Record-WindowsNoEditor_PTBR_P.pak` é trocado. O painel recusa pacotes desconhecidos. Em caso de erro, preserve o arquivo e comunique a equipe.

## Quem pega o quê

Abra a [planilha de revisão](https://docs.google.com/spreadsheets/d/1G22ASNigXnCVlxNJaxfyPU6LtyWdH_W4-3QoWNKX-38/edit?gid=441206858#gid=441206858). A divisão segue uma linha por arquivo. A aba Demo contém oito arquivos do prólogo e treze do capítulo 1. Para vozes, procure o personagem em Compartilhados. O arquivo de missões do capítulo 6, por exemplo, tem falas da igreja usadas na demo.

1. No painel, clique em **Atualizar equipe**. A consulta lê as quatro abas públicas. O texto fica no computador. Sem internet, o painel mantém a divisão local. Confira a reserva no Google Sheets antes de começar.
2. Escolha uma linha sem responsável marcada **Livre**. Clique no link da planilha em **Detalhes** para abrir a linha no Google Sheets. Escreva seu nome na coluna D e escolha a etapa em E. Se houver um nome mesmo com a etapa Livre, fale com a pessoa antes de assumir o trecho. O filtro Livre já exclui essas linhas.
3. Para trabalhar no mesmo arquivo com alguém, combinem a divisão por cenas ou IDs e anotem os limites em J. A aba e o trecho continuam os mesmos. Evitem editar os mesmos IDs.
4. Comece pela main atualizada no VS Code. O botão **⋯ → Enviar revisão** pode criar uma branch como revisao/seunome-prologo-02 no primeiro envio. Se já tiver alterações locais, preserve-as na sua branch antes de trocar de base. O ZIP serve para experimentar o painel. Para publicar pelo Git, use o clone do projeto.
5. Ao pausar, copie o último ID revisado para H. Em I, registre a branch ou o PR. Use J para a variante testada, versão do instalador ou dúvida. As colunas F e G contam entradas e traduções preenchidas. A confirmação humana depende da etapa.
6. Clique em **Atualizar equipe** de novo ao voltar. Filtre por responsável e trecho. **Último ID** abre a fala anotada em H quando a chave pertence ao arquivo. **Marcar ponto** é um favorito local e independente.
7. Clique em **⋯ → Enviar revisão**. Confira os arquivos e as diferenças no VS Code. Na main, escolha um nome novo para a branch. Em revisao/ o painel continua na branch atual. Clique em **Confirmar e publicar** para criar o commit e enviar. Use o [fluxo manual](README.md#alternativa-manual-pelo-git) para forks, mudanças fora de Textos e Imagens ou para enviar só parte de um arquivo. Confira a branch no GitHub, escolha **PR pendente** na planilha e avise o responsável com o link e o último ID.
8. Se o envio falhar, preserve a pasta e a branch. Envie os arquivos de texto modificados ou um diff com a base usada. Um pacote de jogo pode misturar versões e não traz o histórico.

As atualizações da planilha são manuais. O painel lê os dados quando solicitado, sem gravar no Google. Se os nomes das áreas ou trechos forem alterados, confira os links dos arquivos e o mapeamento em apoio/divisao.json antes de distribuir uma nova versão.

## Rubis e tratamentos

Escolha **Rubi no PT-BR** para ver as falas já marcadas. Em **Rubi no JP**, confira o texto de baixo e a leitura acima. A busca aceita os dois. Para editar, use a marcação nativa do jogo. A prévia desenha a leitura sobre a base e estima a quebra. Confira a altura e a cor no jogo com o idioma inglês.

A base inclui os rubis dos diálogos e do histórico no idioma inglês. No prólogo, **Wizards** apareceu sobre **Magos** na primeira e na segunda linha da fala e na entrada selecionada do histórico. Confira também o encaixe nas caixas de NPCs e no histórico sem seleção. Para relatar um problema, envie o ID da fala e uma captura da caixa inteira.

No PT-BR, clique no rubi abaixo do texto para selecionar a marcação e abrir a página correspondente da prévia. Se faltar um rubi previsto, selecione a palavra ou expressão em PT-BR e clique em **Aplicar à seleção**. O painel também aceita a seleção inteira de `Magos (Wizards)`. Salve a fala. **Rubi no patch** indica que a fala coincide com o pacote instalado e que a base dele inclui a interface de rubis. Se aparecer **Atualize o patch**, feche a demo e use **Patch de teste → Recompilar e instalar**. Confira a exibição em jogo depois de recompilar.

| No japonês | No campo PT-BR |
|---|---|
| 魔術師 com leitura ウィザード ou ウイザード | `<ruby=Wizard>Mago</ruby>` ou `<ruby=Wizard>Maga</ruby>` |
| O mesmo termo no plural | `<ruby=Wizards>Magos</ruby>` ou `<ruby=Wizards>Magas</ruby>` |
| 最上級のハッカー com leitura ウ ィ ザ ー ド | `<color=RED><ruby=Wizard>Hacker de Primeira Classe</ruby></color>` |
| 視力 com leitura ひかり | `<ruby=luz>visão</ruby>` |
| 霊子虚構世界 com leitura ＳＥ．ＲＡ．ＰＨ ou セラフ | `<ruby=SE.RA.PH>Mundo Virtual de Spiritrons</ruby>` |
| 猶予期間 com leitura モラトリアム | `<ruby=Moratorium>período de preparação</ruby>` (maiúscula no início da frase) |
| 暗号鍵 com leitura トリガーキー | `<ruby=Trigger Key>Chave Criptográfica</ruby>` |
| １つ目の暗号鍵 com leitura プライマリトリガー | `<ruby=Primary Trigger>primeira Chave Criptográfica</ruby>` |
| ２つ目の暗号鍵 com leitura セカンダリトリガー | `<ruby=Secondary Trigger>segunda Chave Criptográfica</ruby>` |
| 魔術師 conforme a leitura | `<ruby=Magus>Mago</ruby>`, `<ruby=Magi>Magos</ruby>`, `<ruby=Caster>Mago</ruby>` ou `<ruby=hacker>Mago</ruby>` |
| 犬 com leitura チャッピー | `<ruby=Chappy>cachorro</ruby>` |
| 奏者 com leitura マスター | `<ruby=Mestre>Maestro</ruby>` |
| 無限の剣製 | `<ruby=Unlimited Blade Works>Criação Infinita de Espadas</ruby>` |
| 刺し穿つ死棘の槍 | `<ruby=Gáe Bolg>Lança Farpada que Perfura com a Morte</ruby>` |
| 熾天覆う七つの円環 com leitura ロー・アイアス | `<ruby=Rho Aias>Sete Anéis que Embalam os Céus Ardentes</ruby>` |

Quando トリガーキー aparece sozinho, use Chave Criptográfica sem rubi. No inventário, mantenha a letra grega em cada nome, de Chave Criptográfica α até Chave Criptográfica ξ.

Em **NPC_01_0442_0030**, o ordinal fica fora da leitura. Escreva `segunda <ruby=Trigger Key>Chave Criptográfica</ruby>`. O título **Mundo Virtual de Spiritrons** mantém as maiúsculas mesmo sem rubi em MINIGAME_TEXT_0001. Preserve “mundo virtual” quando for uma descrição comum.

Para Fantasmas Nobres, traduza o significado da base e mantenha a grafia do Nome Verdadeiro na leitura. Confira se o JP usa Rho Aias, Rho Five Aias ou Rho Seven Aias. Se o original só trouxer o nome, preserve o nome sozinho. Consulte os pares em `apoio/revisao.py`.

Para **Tamamo**, use “meu amo” para ambos os Hakunos. Em ご主人様 com leitura マスター, escreva `<ruby=Mestre>meu amo</ruby>`. Artigos e preposições ficam fora. Em EVENT_00_04_55_0042, só o primeiro chamado recebe rubi. Em EVENT_00_05_47_0012, a leitura あなた dá “você”. Mantenha “O Mestre aqui é você” e “A Mestra aqui é você”.

Mantenha cor, centralização, pausas e voz nas posições exigidas pelo EN. Deixe a pontuação fora do rubi. O painel confere os pares pelo japonês de cada ID. Uma ocorrência de “Wizard” sozinha não basta. Para o apelido da Fujimura, escreva Tigresa, inclusive “Tigr...” ao interromper. Para o nome em 大河, use Taiga.

### Gênero de Hakuno

Identifique quem fala e a quem cada palavra se refere. Mesmo quando JP e EN trazem uma única forma, o português pode exigir artigo, pronome, título ou adjetivo diferente. Por exemplo, em NPC_01_0325_0020_00, `<honorific m=o Mestre f=a Mestra> sem memória` se refere a Hakuno. O NPC continua dizendo “eu sou o Mestre com memória ruim”. Na rota da Tamamo, o casal pode dizer “um pelo outro” ou “uma pela outra” sem mudar “meu amo”.

Mantenha **Servo** como termo de classe, inclusive para mulheres. Use **Mestre/Mestra** segundo a pessoa a quem o título se refere. Em trechos exclusivos de uma rota, escreva a forma correspondente. Em falas comuns, preserve os seletores. Você pode editar livremente as palavras e a pontuação de cada opção no PT-BR, inclusive frases com espaços. Por exemplo, `<honorific m=o meu Mestre f=a minha Mestra>` pode virar `<honorific m=meu Mestre f=minha Mestra>`. Mantenha `m=` antes de `f=`, uma opção preenchida de cada lado e a mesma quantidade de seletores. Não coloque comandos, variáveis ou quebras dentro das opções nem seletores dentro de rubis.

Para mudar a redação, basta salvar a fala no painel. O arquivo `apoio/tratamentos.json` registra os seletores adicionais do PT-BR por chave. Só é preciso alterar esse cadastro ao acrescentar ou remover seletores adicionais. Em falas que também têm um seletor de gênero no EN, mantenha os adicionais depois dos originais.

Para conferir uma fala nos dois gêneros, abra **Ajustar caixa, nome e variantes** e selecione **Masculino / 0** ou **Feminino / 1**. A escolha vale só para a prévia. Em EVENT_01_02_43_0082, “meu amo” fica fixo e `<honorific m=Ele f=Ela>` acompanha Hakuno. Preserve os seletores do arquivo e mantenha os rubis separados deles. O título do contrato é Mestre ou Mestra. “Querido” e “Querida” cabem para Darling dirigido a Hakuno. Nas missões do casal, Querido é o nome do NPC.
