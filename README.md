# Fate Café · Revisão de Fate/EXTRA Record

Tradução de fãs em português brasileiro para a demo de PC, build 26911277. Aqui ficam os textos em revisão, os rótulos das imagens e o painel local. Há spoilers e material de capítulos posteriores. Para trabalhar com a equipe, use Git, Python 3.10 ou mais recente e, se preferir, VS Code.

[Como colaborar](#revisão-em-equipe) · [Divisão da revisão](REVISORES.md) · [JP e EN incluídos](#referências)

## Atualização para quem já está revisando

Podem continuar as revisões. Salvem as alterações na própria branch, usem **Atualizar com a main** e reabram o painel. Com a demo fechada, cliquem em **Patch de teste → Recompilar e instalar**. Abram o jogo em inglês. Os rubis dos diálogos e do histórico estão incluídos no mesmo pacote. Se a leitura ficar cortada ou sumir, enviem o ID da fala e um print da caixa inteira.

## Comece aqui

No VS Code, use **Ctrl+Shift+P → Git: Clone** e cole `https://github.com/ThiagoKrz/FateExtraRecord-PT-BR.git`. Abra a pasta e pressione **Ctrl+Shift+B**. Também dá para abrir **Abrir painel.cmd**. Deixe o terminal aberto. Para enviar mudanças, configure seu nome e e-mail no Git e entre na conta do GitHub com acesso ao repositório.

1. **Atualizar equipe** consulta a planilha. Reserve o trecho no Google Sheets e confira as variantes da cena.
2. **Ler falas** no Chrome ou Edge permite escolher a janela da demo. Deixe a fala aparecer por inteiro. **Flutuar** mantém o editor por cima. Use **Área da fala** para ajustar o recorte e resolver empates.
   O painel abre em **Por arquivo**. Mude para **História** para seguir a ordem do jogo por rota. Os dois modos acompanham a leitura e a janela flutuante. [Veja como usar](REVISAO-EM-JOGO.md#escolher-o-modo-de-navegação).
3. Confira o JP, consulte o EN e edite PT-BR. **Ctrl+S** salva no computador. A leitura espera quando há uma edição pendente.
4. Feche a demo e escolha **⋯ → Patch de teste → Recompilar e instalar**. Confirme a pasta e abra o jogo em inglês. Para desfazer, feche a demo e clique em **Restaurar anterior**.
5. **⋯ → Enviar revisão** mostra os arquivos e sugere uma branch. Confira o diff no VS Code, confirme e mande ao Thiago o link que aparecer. O patch de teste fica no computador.

Você pode revisar sem o jogo. A busca manual funciona com palavras nos três idiomas ou um ID como `EVENT_00_01_01_0010`. O leitor e o instalador são para Windows. A revisão pelo ZIP funciona localmente. Para enviar pelo painel use o clone oficial.

## Durante a partida

[Guia da janela flutuante e da equipe](REVISAO-EM-JOGO.md) · [Divisão no Google Sheets](https://docs.google.com/spreadsheets/d/1G22ASNigXnCVlxNJaxfyPU6LtyWdH_W4-3QoWNKX-38/edit?gid=441206858#gid=441206858)

Use **Flutuar** no Chrome ou **⋯ → Em partida**. Em janelas estreitas o modo de partida é automático. **Seguir cena** reúne entradas do mesmo trecho. Em **Contexto**, confira o contexto do objeto e quem está falando.

1. Abra **Abrir painel.cmd** e mantenha a janela do terminal aberta. No VS Code também funciona **Ctrl+Shift+B** com a pasta deste repositório aberta.
2. Clique em **Atualizar equipe** para consultar as reservas. A busca começa em **Todas as abas**, inclusive os arquivos de pós-demo. Para limitar os resultados, selecione uma aba. Busque três ou quatro palavras da tela. A busca aceita japonês, inglês, português e ID. Ignora acentos e quebras. Confirme a pasta, a cena e a variante se houver repetições.
3. Leia JP, consulte EN para os comandos e edite PT-BR. Use Enter para quebrar uma linha. Preserve comandos, variáveis e pausas. Onde o painel indica **livre**, use até três linhas. Nas demais falas siga as contagens indicadas. Em **Comparar com o patch**, confira a diferença. Salve pelo botão ou com **Ctrl+S**.
4. O caminho em **Detalhes** abre a linha no VS Code. Use **Alt+↓** e **Alt+↑** para navegar nos resultados. Se outro editor alterar a mesma linha, copie sua proposta e reinicie o painel. Depois de trocar de branch ou receber mudanças, reinicie também.
5. A montagem local valida os textos e reutiliza as artes publicadas. Rótulos de imagem alterados precisam ser renderizados pela equipe antes de instalar. Consulte o guia acima para os requisitos do leitor e do patch.

## Tema e tamanho da caixa

No menu **⋯ → Tema**, escolha sistema, noturno, claro ou alto contraste com fundo preto ou branco. A preferência fica no navegador.

Na aba **Fala**, a prévia aparece logo abaixo do PT-BR e acompanha a digitação. Em falas com várias páginas, use o seletor acima da caixa. A aba **Prévia** mostra a largura em pixels, o número de linhas e os ajustes da simulação. O texto em vermelho fica além da área prevista. O aviso amarelo indica margem pequena ou uma variável que depende do jogo. Mude o perfil, a página e os exemplos de nome e habilidade se necessário. O alerta não bloqueia a gravação. Tags inválidas e quebras incompatíveis bloqueiam.

Os valores de referência vêm dos widgets WBP_HXCutScene da demo, nas propriedades EnglishSettings, WrapTextAt e PreviewLineNum. Diálogo usa 1.800 unidades e três linhas, combate 1.540 e uma linha, legendas cerca de 1.855 e duas linhas. O painel escolhe um perfil pelo tipo da chave. A escolha, a escala e a quebra automática são aproximações. PreviewLineNum não garante o limite em tempo de execução. A interface comum usa medidas genéricas e os rótulos de imagens usam as áreas de desenho. Confira o resultado no jogo. A Roboto Condensed local é usada quando disponível, com fonte alternativa nas demais instalações.

## Se preferir o VS Code

Use **Ctrl+Shift+F** com um trecho curto. Cada linha contém uma chave, um espaço, o sinal de igual e o texto. Edite apenas o que vem depois de ` = `. Nas linhas sem tradução, acrescente um espaço depois de `=` e digite a tradução. Use `|` para cada quebra e `\s` para espaço obrigatório na ponta. Não troque IDs, a ordem das linhas nem os nomes dos arquivos. O inglês continua no jogo enquanto a linha estiver vazia. Confira o japonês antes de preencher.

| Pasta | Conteúdo |
|---|---|
| Textos/00-Prologo e 01-Capitulo-1 | História, NPCs, cenas, conversas de combate, Servos e missões |
| Textos/Interface, Combate e Itens | Menus, tutoriais, nomes e efeitos de cartas, inimigos e objetos |
| Textos/Matrix e Personagens | Fichas, nomes e atributos |
| Textos/Vozes e Variantes | Falas por código de personagem e conversas CV de outras variantes |
| Textos/Pos-demo | Capítulos 02 a 08, incluindo a transição |
| Imagens | Rótulos de 44 faixas e 29 tutoriais. Uma palavra de uma faixa pode controlar três camadas de cor. |

## Atualizar a branch sem usar o terminal

1. Salve a fala atual e feche outros painéis da mesma cópia.
2. Clique em **⋯ → Atualizar com a main** e confirme. O painel busca a versão do GitHub e incorpora as alterações na branch aberta. Ele não publica sua revisão nem troca de branch. **Atualizar equipe** continua consultando apenas a planilha.
3. Se já estiver atualizado, continue na mesma aba. Ao receber mudanças pelo **Abrir painel.cmd**, espere a nova aba abrir e feche a anterior. A captura do jogo precisa ser iniciada novamente.
4. Se a main também mudou um arquivo com edições locais, o painel interrompe a operação. Confira e faça um commit das suas alterações na sua branch pelo VS Code antes de tentar de novo. Se houver conflito entre commits, peça ajuda para comparar as duas versões. Não descarte a sua revisão.

**Se ainda não aparecer o botão**, feche o painel e abra a pasta do clone no VS Code. Confira sua branch no canto inferior esquerdo. Use **Ctrl+Shift+P → Git: Pull from... → origin → main**. Se o VS Code avisar sobre um conflito ou uma alteração local, não descarte os arquivos. Confira as diferenças antes de prosseguir. Quando terminar, reabra o painel.

## Revisão em equipe

**Enviar revisão** funciona direto com os arquivos salvos. Se você já usou o botão **+** no VS Code, o painel inclui os arquivos preparados por inteiro e os commits da branch. As demais edições locais ficam para o próximo envio. Confira a lista antes de confirmar. A prévia identifica os commits pendentes e as edições locais que vão entrar no próximo commit.

Se a conexão cair durante o envio, continue na mesma branch. Abra **Enviar revisão** novamente e confira a lista. Se o painel já criou o commit com os arquivos preparados, ele tenta reenviar esse commit e mantém os outros rascunhos no computador. Caso outra pessoa tenha enviado mudanças para a mesma branch, salve seu trabalho e use **Git: Pull** no VS Code. Depois reabra o painel.

- **Duas versões do mesmo arquivo** significa que você editou o arquivo depois de prepará-lo. Confira as diferenças no VS Code com **Ctrl+Shift+G**. Clique em **+** na versão em **Alterações** para incluir o arquivo inteiro ou use o VS Code para enviar apenas os trechos escolhidos.
- **Mesclagem em andamento** significa que o Git ainda está juntando duas versões. Conclua a operação pelo VS Code e reabra o painel. É normal que o GitHub exiba arquivos vindos da main ao comparar um commit de mesclagem com a versão anterior da sua branch. Confira a aba **Files changed** do PR para ver o que a revisão acrescenta à main.

O painel envia alterações de textos e rótulos no clone oficial. Confira o que alterou em **Controle do Código-Fonte** no VS Code. Depois que seu PR for integrado, você pode ficar na mesma branch e usar **⋯ → Atualizar com a main**. Continue a revisão na nova aba e só use **Enviar revisão** quando tiver mudanças novas.

### Alternativa manual pelo Git

1. Combine o trecho com o responsável e confira [REVISORES.md](REVISORES.md). Se você tiver permissão de escrita, clone este repositório. Caso contrário, faça um fork pelo GitHub e clone o seu fork.
2. Crie sua própria branch a partir da `main` atualizada. Troque `seu-nome` e `prologo` pelo seu apelido e pela sua parte. Se for um fork, sincronize a `main` com o projeto antes de começar.

```bash
git switch main
git pull --ff-only
git switch -c revisao/seu-nome-prologo
```

3. Registre sua parte, faça as correções pelo painel e salve. Ao terminar, feche o painel, valide e leia as mudanças antes do envio.

```bash
python -X utf8 apoio/revisao.py
git status --short
git diff
git add -p -- Textos Imagens REVISORES.md
git diff --cached
git commit -m "Revisa o prólogo"
git push -u origin HEAD
```

4. Mande ao Thiago o link da branch, o trecho concluído, o último ID e eventuais dúvidas. Ele abre o pull request, integra a revisão e monta o patch. Mantenha a branch até a integração.

Reserve o arquivo na [planilha da equipe](https://docs.google.com/spreadsheets/d/1G22ASNigXnCVlxNJaxfyPU6LtyWdH_W4-3QoWNKX-38/edit?gid=441206858#gid=441206858) e dúvidas em [REVISORES.md](REVISORES.md). Use uma branch por frente e alterações pequenas. Combine antes de trabalhar no mesmo arquivo. A referência japonesa determina o sentido, inclusive nas diferenças com o inglês. Preserve a voz do personagem, o gênero da variante, a ordem das revelações e os controles. O status de revisão humana é registrado pela pessoa responsável.

Execute `python -X utf8 apoio/revisao.py` ou a tarefa **Validar textos e imagens** no VS Code. Confira o diff antes de enviar. O painel cria cópias locais em `.local/historico`. O servidor só escuta no próprio computador. Pare com Ctrl+C no terminal.

## Referências

O painel e a busca por terminal consultam as 45.809 entradas de texto em japonês e inglês da demo 26911277 pelo ID. O arquivo `apoio/referencias.jsonl` é somente para consulta. A tarefa **Validar textos e imagens** verifica a integridade dele. Edite apenas os campos PT-BR.

Os 454 rótulos de imagens são separados. As prévias de imagens dependem dos arquivos da máquina de montagem. A comparação de textos usa o patch reconhecido na Steam quando disponível. Mantenha pacotes, arquivos binários originais, artes, modelos, trilhas, dublagem, fontes e backups fora do Git. A lista de inclusão é fechada. Não use git add -f. Para adicionar arquivos ao projeto, revise a lista e o catálogo primeiro.
