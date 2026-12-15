---
name: oracao-viral
description: Cria Shorts/Reels/TikToks de oração de 1 minuto no estilo cinematográfico adulto (imagens realistas feitas por IA, luz dourada, título no alto, legenda karaokê, "AMÉM" no fim), em qualquer língua. A pessoa diz o que quer (salmo, oração da manhã, oração pela família, desafio, história...) e o idioma; a skill pesquisa os vídeos de oração que estouraram naquele idioma, escolhe o formato que combina com o pedido, escreve o roteiro, grava a voz com emoção, manda a IA gerar e confere cada imagem, monta, confere as metas e depois lê as métricas pra se corrigir. Use quando pedirem vídeo de oração, salmo, devocional, vídeo para canal cristão ou citarem esta skill.
---

# Oração viral (qualquer língua, imagens de IA)

Adaptação da skill `shorts-virais`. A diferença: aqui as cenas **são imagens realistas geradas por IA** (não desenho em código), no estilo dos canais de oração adultos que mais crescem, e o vídeo pode sair **em qualquer idioma**.

Pastas:
- `motor/` o que é igual em todo vídeo.
  - `film/film.py` monta cada quadro: imagem com movimento lento (Ken Burns), raios de luz, partículas, título no alto, legenda karaokê, palavra final e "siga".
  - `tools/` `imagens.py` (gera as imagens), `voice.py`, `sound.py`, `shot.py`, `render.py`, `medir.py`, `outliers.py`, `seo.py` (pesquisa de SEO pra postar), `metricas.py`, `plataformas.py` (volume de cada plataforma), `amostra_voz.py` (amostra da voz pro Chatterbox a partir de um link ou vídeo), `limpa.py` (tira metadados), `confere_envio.py` (confere se é o master antes de postar), `elenco.py` (elenco fixo do canal).
- `projetos/<nome>/` um vídeo: `falas.json` (roteiro e voz), `cenas.json` (imagens), e as saídas `imagens/`, `voz/`, `audio/`, `render/`. Exemplos: `salmo23-pt` (português) e `salmo23-en` (inglês).
- `referencias/` formatos, idiomas, estilo visual, vozes, pesquisa de outliers, postagem com SEO, canal do YouTube, variação e semana em lote, monetização, métricas.
- `atualizar.py`, `VERSAO`, `CHANGELOG.md`: a conferência de versão nova.
- `aprendizados/` um arquivo por canal/idioma com o que as métricas ensinaram, e `historico-<canal>.md` com uma linha por vídeo feito (título, gancho, capa, CTA, trilha, visual). **Leia os dois antes de escrever** e não repita o que já saiu.

**A regra principal é monetizar.** Todo vídeo tem que poder ser monetizado: original, diferente dos anteriores do canal (o YouTube recusa canal com vídeos repetitivos, inclusive os feitos com IA), com trilha sem direitos de terceiros e com o aviso de IA quando a plataforma pedir. Veja `referencias/monetizacao.md` e `referencias/variacao-e-lote.md`.

## Antes de tudo: a skill está na versão nova?
Ela é atualizada sempre. **Antes de cada vídeo**, na pasta da skill, rode `python atualizar.py`.
- "TEM VERSÃO NOVA": rode `python atualizar.py --atualiza`, conte à pessoa em uma linha o que mudou (sai na tela, do `CHANGELOG.md`) e **leia este SKILL.md de novo**, porque as regras podem ter mudado.
- Sem internet ou sem acesso (ou se a atualização der qualquer erro): **não trave e não vá conferir na mão**. Avise numa linha ("não consegui checar atualização, sigo com a versão X") e siga com a versão que tem.
- Se a pasta não puder ser gravada (skill instalada só pra leitura), diga que tem versão nova e que a pessoa baixa de novo do GitHub.
Versão desta pasta: arquivo `VERSAO`.

Todos os comandos rodam **de dentro da pasta do projeto**: `cd projetos/meu-video` e `python ../../motor/tools/X.py`.

## O padrão (o que todo vídeo precisa ter, seja qual for o formato)
Isso é fixo. O **formato** (o que acontece no roteiro) muda conforme o pedido; o padrão de qualidade, não.
- **Capa = primeiro quadro.** O feed, o perfil e o Shorts mostram o primeiro quadro como capa. Então a imagem da cena 1 é a mais bonita do vídeo, e o título da capa (`"capa"` no `falas.json`, 3 a 6 palavras com a palavra que as pessoas buscam) já aparece inteiro no 0 s, sem animação. Sai `render/capa.png`; no vídeo deitado sai também `render/thumb.jpg` (thumbnail 1280x720 pro YouTube).
- **Gancho em 0-2 s**: a primeira frase fala direto com a pessoa ("Se este vídeo chegou até você...", "Don't scroll past this prayer...") e a primeira imagem já é bonita e forte.
- **1 minuto** (57 a 63 s). O `medir.py` reprova fora disso. Nunca acelere a voz pra caber: corte ou acrescente uma frase.
- **Imagem nova a cada 2-3,5 s**, sempre se mexendo. Nada parado.
- **Título no alto** (2-4 palavras, branco com contorno) que muda a cada parte, e **legenda karaokê** com a palavra falada em amarelo.
- **Texto sempre inteiro dentro da tela**: legenda de 1 a 3 palavras por vez (nunca a frase toda numa linha), centrada. Deitado: 5% de margem em volta. O `film.py` já faz isso e o `medir.py` confere; **se for montar o vídeo com outro programa, siga as mesmas regras** e olhe os quadros.
- **Zona segura do TikTok e do YouTube Shorts ao mesmo tempo (vale pra qualquer vídeo em pé):** todo texto (capa, título, legenda, cartões, palavra do comentário, "siga", faixas) fica entre **x 120 e 900** e **y 240 e 1420** num quadro de 1080x1920. Embaixo (último ~26%) ficam nome do perfil, descrição, música e o título do Shorts; na direita (~17%) ficam curtir, comentar, compartilhar; no alto, a barra do app e o corte 3:4 da capa no perfil. Nunca ponha texto ou faixa com escrita nessas áreas, nem "bem embaixo". Fundo e cenário podem ir até a borda; só o que é importante fica dentro. O `medir.py` confere todo texto desenhado.
- **Legenda grande:** nunca menor que o mínimo do motor (~5% da altura em pé). Se o pedaço não cabe numa linha, vai em 2 linhas em vez de diminuir. Legenda miúda some na tela do celular. O `medir.py` confere ("legenda grande").
- **Texto nunca em cima de rosto:** todo texto (título, legenda, palavra do comentário e o "siga" do fim) fica na faixa de cima, e as imagens deixam essa faixa livre: o `imagens.py` põe no prompt de toda cena "rostos e sujeito no meio, terço de cima com fundo limpo". Ao conferir cada imagem (Passo 4), reprove a que tiver rosto no terço de cima. No fim, olhe o quadro do AMÉM e do "siga": se tampar rosto, troque a imagem da última cena.
- **Medir 100% antes de entregar:** com qualquer AJUSTAR, corrija e renderize de novo. Nunca entregue nem poste vídeo que não passou em todas as metas.
- **Voz calma e com emoção** (sem pressa, com respiro), no ritmo do perfil de oração.
- **Final**: uma palavra pra comentar (AMÉM / AMEN / AMÉN...) e "siga" curto, voltando pro primeiro quadro (loop).
- **Sem pedir inscrição no meio.**
- **Extremamente viral**: copie a estrutura de quem estourou no idioma (Passo 1), não a sua opinião de como deveria ser.

## Passo 0: perguntar antes de gerar
Numa mensagem só:
1. **O que é o vídeo** (salmo, oração pela família, pela manhã, por cura, desafio de dias, história...). Se a pessoa não disser, sugira 3 ideias a partir da pesquisa.
2. **Idioma e país** do público (ex.: português do Brasil, inglês dos EUA, espanhol do México).
3. **Canal**: nome, cor de destaque, e a frase de "siga" que ela usa.
4. **Voz**: ElevenLabs com a voz dela (`ELEVENLABS_API_KEY` e `ELEVENLABS_VOICE_ID` no `.env`), a voz dela clonada grátis no PC (Chatterbox, com uma amostra de 10 a 20 s; a amostra pode vir do link de um vídeo dela, e a skill procura sozinha o trecho limpo, mas antes pergunte se a voz é dela ou autorizada) ou voz grátis pronta (Kokoro / Edge).
5. **Imagens**: qual IA de imagem ela tem (veja o Passo 4).
6. **Formato da tela**: Short em pé (1080x1920), vídeo normal deitado (1920x1080) ou os dois. Vai em `"tela"` no `falas.json` (`"vertical"` ou `"horizontal"`).
7. **Onde vai postar** (TikTok, YouTube, Instagram, Facebook, Kwai). Vai em `"plataformas"` no `falas.json`; sai um vídeo pra cada uma, com o volume certo dela.
8. **Um vídeo ou a semana?** Se for a semana (ou vários), faça o calendário em lote (abaixo).
9. **Trilha**: feita em código pela skill (muda sozinha a cada vídeo) ou uma música que ela gerou numa IA de música (Suno, Udio, ElevenLabs Music...).
10. **Mais canais**: se ela quer montar canais em outros idiomas com o mesmo tema (um canal por idioma). Só pergunte; não crie nada sem ela pedir.
11. **Personagem fixo?** (só na primeira vez de cada canal) O canal tem uma pessoa que aparece em todo vídeo (quem ora, uma família, um pastor)? Se sim, crie o arquivo de elenco do canal (descrição visual fixa em inglês, foto de referência do rosto se tiver, estilo das imagens, voz por motor, jeito de falar) **na pasta dela, fora da skill** (ex.: `~/canais/<canal>/elenco.json`) e aponte cada vídeo pra ele com `"elenco"` no `falas.json`. Nos próximos vídeos, leia o elenco e não pergunte de novo. Se não, siga como sempre. Veja `referencias/elenco.md`.
Mostre **roteiro e lista de cenas** e espere o ok antes de gerar voz, imagens e vídeo.

## Passo 0,5: analisar os vídeos já postados (obrigatório antes de cada vídeo)
Antes de pesquisar e escrever qualquer vídeo novo, olhe o que já foi postado no canal. É assim que o próximo sai melhor pra aquele nicho e aquele público. Nunca pule quando o canal já tem vídeo postado.
1. **Quais vídeos**: os postados há **mais de 48 h** (antes disso os números ainda mudam). Os mais novos que 48 h só entram na lista "esperando".
2. **Se a IA estiver logada no canal** (YouTube Studio, TikTok Studio, Instagram, Facebook, Kwai) ou tiver a API com as credenciais da pessoa: abra cada vídeo e leia os gráficos. No YouTube: curva de retenção, "continuaram assistindo" (assistiram x deslizaram), duração média, views, taxa de cliques da capa, de onde veio o público, curtidas, comentários, compartilhamentos, inscritos ganhos. No TikTok e nos outros: retenção, tempo médio, % que viu até o fim, de onde veio. Com a API: `python ../../motor/tools/metricas.py --canal` mostra o painel de todos de uma vez, e `--api ID_DO_VIDEO` (de dentro da pasta do vídeo) liga cada queda da curva à fala e à cena.
3. **Se não estiver logada**: se a pessoa já mandou os prints da aba de análise (ou o CSV) junto do pedido, use (veja `referencias/metricas.md`). **Se não mandou, ou se o pedido é um teste, não pare pra perguntar**: diga numa linha "Este vai sem a análise das métricas; quando quiser, me mande os prints dos vídeos com mais de 48 h" e siga direto pro roteiro.
4. **O que tirar**: o vídeo que foi melhor (repita a estrutura dele com outra situação; **se ele pegou, os próximos 3 a 5 vídeos ficam no mesmo assunto**, enquanto a onda dura, porque um vídeo que pega puxa os anteriores do canal junto), o pior (não repita gancho, capa e tema), o segundo em que a curva cai em cada um, e o que os comentários pedem. Anote em `aprendizados/<nicho>.md` e na linha do vídeo em `aprendizados/historico-<canal>.md`.
5. **Mostre à pessoa em 3 a 5 linhas** o que os números dizem e o que vai mudar no próximo vídeo, junto com o roteiro.
Canal sem nenhum vídeo postado (ou todos com menos de 48 h): diga isso numa linha e siga.

## Passo 1: pesquisar o que deu certo NAQUELE idioma
Veja `referencias/pesquisa-outliers.md`.
- Com `YOUTUBE_API_KEY`: `python ../../motor/tools/outliers.py "morning prayer" --pais US --idioma en` (troque termo, país e idioma). Sem chave, pesquise na web.
- **Outlier** = views muito acima dos inscritos do canal (5x ou mais). Pegue 3 a 5 do mesmo tipo do pedido. **Só vale outlier de canal parecido com o nosso** (sem o criador aparecendo, oração ou mensagem narrada com imagens): se a pessoa que aparece é conhecida ou o canal vive da imagem dela, quem trouxe a view foi ela, não o tema. Esse vídeo não entra.
- **Leia a transcrição do vencedor** (vidIQ, ou "Mostrar transcrição" na descrição do YouTube) pra marcar em que segundo entra cada parte (gancho, pedido, versículo, final). Use isso pra copiar o **ritmo**, nunca o texto. Olhe também a capa e o título dele pra entender o que fez clicar, e faça os seus diferentes.
- De cada um anote só a **estrutura**: o gancho, como divide as partes, o que mostra nas imagens, quanto tempo fica em cada uma, o final. Nunca copie texto, imagem ou voz de ninguém.

## Passo 2: escolher o formato e escrever o roteiro (140-170 palavras)
Escolha o formato em `referencias/formatos.md` **pelo pedido da pessoa e pelo que a pesquisa mostrou**, não por hábito.
- **Contagem (DIA 1, DIA 2, contador) só existe no formato "desafio de dias"**, e só quando a pessoa pedir ou a pesquisa mostrar que é o que está estourando naquele tema. Num salmo, numa oração da manhã ou numa oração pela família, **não tem contagem**.
- Varie gancho, títulos e palavra final de um vídeo pro outro.
- Escreva no idioma do público, do jeito que se fala lá (não tradução literal). Para textos bíblicos use uma tradução de domínio público ou escreva com suas palavras (veja `referencias/idiomas.md`).

`falas.json`: cada fala tem `fala` (com a marcação de emoção em inglês), `legenda` (o texto limpo da tela), `pausa`, e `titulo` quando começa uma parte nova. Uma fala pode ter `velocidade` própria (ex.: 0.8) se soar apressada. Em `final`: `palavra`, `siga`, `canal`. Em `capa`: o texto da capa (primeiro quadro).

**Trilha**: diferente em todo vídeo. Sem música própria, o `sound.py` faz uma em código e sorteia tom, progressão e andamento pela semente (`"trilha": {"semente": N}`; sem isso, sai do título). Com música feita por IA, salve como `audio/musica.mp3` (ou `"trilha": {"arquivo": "...", "fonte": "Suno, data"}`) e anote a fonte. Nunca a mesma trilha em dois vídeos.

## Passo 3: voz com emoção
Leia `referencias/vozes.md` (perfil "oração / fé") e `referencias/idiomas.md` (voz por idioma).
- `python ../../motor/tools/voice.py`. Motores: `eleven` (ElevenLabs), `chatterbox` (voz da pessoa clonada grátis no PC, 23 idiomas, emoção por fala; veja `referencias/vozes.md`), `kokoro` (grátis; lê no idioma da `"lingua"` do `falas.json` e avisa se a voz for de outro idioma: em inglês `am_adam`, `af_heart`; em português `pm_alex`, `pf_dora`; `lingua_kokoro` força outro) ou `edge` (mais de 100 idiomas). Sem a chave ou sem o Chatterbox instalado, usa a `reserva`.
- Ouça `voz/linhas/` e refaça só a fala que destoar (apague o arquivo dela e rode com `--reusar`).

## Passo 4: imagens feitas por IA (e conferidas por você)
`cenas.json` tem o `estilo` (igual pra todas), os `personagens` (descrição fixa de cada pessoa, pra o rosto não mudar) e a lista de `cenas`: `linha` e `em` (em que fala e em que ponto dela a imagem entra), `prompt` em inglês, `mov` (zoom_in, zoom_out, pan_dir, pan_esq, sobe, desce), `quem` e `ref` (a cena com o rosto que deve ser repetido). Regras em `referencias/estilo-visual.md`. **Com elenco fixo**, a descrição de cada personagem do elenco (`visual`) entra sozinha no prompt das cenas em que ele está em `quem`, o estilo do canal também, e a foto de referência do elenco vai pras cenas sem `ref` (mesmo rosto de um vídeo pro outro). As cenas, a oração e a história continuam mudando a cada vídeo.

Quem gera, nesta ordem:
1. **Ferramenta de imagem conectada ao Claude** (ex.: ElevenLabs, Canva, outra): rode `python ../../motor/tools/imagens.py --provedor manual`, pegue cada prompt de `imagens/PROMPTS.md`, gere no formato do vídeo (em pé ou deitado: o cabeçalho do arquivo diz qual) e salve como `imagens/<id>.png`.
2. `GEMINI_API_KEY` no `.env`: `imagens.py` gera sozinho e usa a imagem de `ref` pra manter o mesmo rosto.
3. `OPENAI_API_KEY`: `imagens.py` gera com gpt-image-1.
4. Nenhuma: `--provedor manual` cria `imagens/PROMPTS.md` (um bloco por cena) pra pessoa colar no gerador que usa (Gemini, ChatGPT, Grok, Meta AI...) e salvar com o nome da cena.
(`--provedor teste` faz imagens provisórias em código só pra testar o vídeo.)

**Abra e olhe cada imagem antes de montar.** Refaça (`--so c07,c12`) a que tiver:
- algo diferente do que a cena pede;
- qualquer letra, texto ou marca d'água;
- mão, dedo ou rosto deformado;
- pessoa com rosto diferente da `ref`;
- o principal fora do centro ou escondido atrás de onde ficam título e legenda;
- rosto no terço de cima (ali ficam título, legenda, AMÉM e "siga") ou no último quarto de baixo (ali fica a interface do app);
- na cena 1 (a capa): se não for a imagem mais bonita do vídeo, refaça até ser.
Pros dois formatos, gere as imagens de cada um num projeto separado (copie a pasta e rode com `TELA=horizontal`): a imagem em pé cortada não fica boa deitada.

## Passo 5: montar e conferir
```
python ../../motor/tools/sound.py    # efeitos suaves + trilha calma, voz bem acima, volume no padrão de cada plataforma
python ../../motor/tools/shot.py     # folha: a CAPA (0 s) + 15 quadros. OLHE antes de renderizar
python ../../motor/tools/render.py   # render/video_<plataforma>.mp4 (master: 1080x1920, 60 fps) + capa.png (--rapido só pra conferir, nunca pra postar)
python ../../motor/tools/medir.py    # as metas do padrão (inclui metadados limpos)
```
Vídeo deitado: `TELA=horizontal` na frente de `imagens.py`, `shot.py`, `render.py` e `medir.py` (ou `"tela": "horizontal"` no `falas.json`). Sai `video_<plataforma>_horizontal.mp4`, `capa_horizontal.png` e `thumb.jpg`.

**Volume por plataforma** (`motor/tools/plataformas.py`): cada vídeo sai no padrão de onde vai ser postado, com limitador de pico, e o `medir.py` confere um por um. Nunca poste o arquivo de uma plataforma em outra: o do YouTube no TikTok soa baixo.
| plataforma | volume (LUFS) |
|---|---|
| TikTok | -11 |
| YouTube (Shorts e normal) | -14 |
| Instagram Reels | -13 |
| Facebook | -13 |
| Kwai | -11 |
O YouTube publica o padrão dele; TikTok, Instagram e Kwai não publicam um número oficial, então a skill usa o que os vídeos fortes de lá medem. Pra outra plataforma, acrescente uma linha em `plataformas.py`.
Só entregue com tudo OK.

**Metadados limpos (passo fixo, antes de entregar qualquer vídeo):** o `render.py` já entrega os vídeos e a capa/thumb sem nome de programa, data, codificador ou EXIF (ffmpeg com `-map_metadata -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact`), e o `medir.py` confere com ffprobe na meta "metadados limpos". Arquivo que saiu de outro jeito (editado em outro programa, cortado, convertido, capa refeita) passa por `python ../../motor/tools/limpa.py arquivo1 arquivo2...` antes de entregar. Só entregue com OK.

## Passo 6: postagem com SEO (todo vídeo)
Siga `referencias/postagem-seo.md`:
- Pesquise: `python ../../motor/tools/seo.py "termo" --pais BR --idioma pt` (no idioma e país de cada público). Mostra o que as pessoas digitam na busca e, com `YOUTUBE_API_KEY`, as tags dos vídeos que bombam.
- **Título e capa modelados dos virais:** pegue os títulos e as capas dos virais da pesquisa, veja a emoção e o molde que fazem clicar e escreva o nosso com o mesmo sentido e gatilho, com palavras nossas; nunca cópia (`referencias/postagem-seo.md`).
- Título com a palavra-chave no começo + curiosidade (um por plataforma), descrição com SEO, 10 a 15 tags do YouTube pesquisadas e **no máximo 5 hashtags** (no YouTube: 1 ou 2 fixas do nicho + 1 que muda a cada vídeo), todas específicas do formato (nada de #shorts, #funny, #viral). Título = gancho + o termo que as pessoas buscam. Tags só do que está no vídeo. Pergunta de conteúdo alterado/sintético: **Não** por padrão; **Sim** só quando o vídeo parece real. Imagem ilustrativa ou estilizada é Não; cena fotorrealista que passe por real é Sim (seção 7 do `postagem-seo.md`). Nada repetido do vídeo anterior.
- Use o que o Passo 0,5 mostrou: o tipo de título e de capa que teve mais cliques, e o horário em que aquele público mais assiste (YouTube Studio > Público > "Quando seus espectadores estão no YouTube").
- Capa: `render/capa.png` (o primeiro quadro); deitado, suba `render/thumb.jpg` como miniatura.
- Entregue o **pacote de postagem**: um bloco de código por item (título, descrição, tags, legenda de cada plataforma).
- Acrescente a linha do vídeo em `aprendizados/historico-<canal>.md` (o próximo vídeo lê e não repete).
- No YouTube, visibilidade **Pública** (nunca "Não listado": não entra no feed e não viraliza).
- **Depois de postar**: entregue o primeiro comentário pronto (a pergunta do CTA, no idioma do canal, diferente a cada vídeo) e o checklist: comentar com a conta do canal, fixar o comentário, curtir o comentário, curtir o vídeo, pôr o vídeo na playlist do tema (a skill diz qual, ou entrega nome e descrição de uma nova se o tema não tiver) e responder os primeiros comentários (`referencias/postagem-seo.md`, seção 9).
- **Sempre o arquivo master** (regra de monetização): suba o vídeo do `render/` como saiu, 1080x1920 em pé ou 1920x1080 deitado, a 60 quadros por segundo. Nunca suba versão comprimida, reduzida ou convertida pra caber em limite de envio de alguma ferramenta. Antes de postar, rode `python ../../motor/tools/confere_envio.py <arquivo>` (confere com ffprobe resolução, quadros e metadados) e só suba com "PODE POSTAR". Se a ferramenta de envio não aceitar o master, pare e diga: quem escolhe o arquivo é a pessoa.
- **Não poste nada sozinho.** Quem posta é o dono do canal; se ele mandar a IA postar e ela tiver acesso, preencha todos os campos.

## Semana em lote (quando pedirem vários vídeos ou a semana)
Siga `referencias/variacao-e-lote.md`: faça o Passo 0,5 primeiro (a semana nova parte do que os vídeos postados há mais de 48 h mostraram), pesquisa uma vez, calendário com dia, horário de postar por país (no fuso do público e no de quem agenda), formato, gancho, capa, palavra-chave e trilha de cada vídeo; nada repetido. Mostre o calendário e espere o ok; depois um projeto por vídeo, todos com o `medir.py` OK, e o pacote de postagem de cada dia. Ao terminar cada vídeo, acrescente a linha dele em `aprendizados/historico-<canal>.md`.

## Canal do YouTube (quando pedirem pra criar ou arrumar o canal)
Siga `referencias/canal-youtube.md`. **Canal novo começa escolhendo e validando um subnicho** (seção 0 dele): estreito, com prova de que tem público. Depois faça a **revisão do canal** (checklist no fim dele): nome, @, foto, capa (banner) que aparece inteira no celular, descrição e palavras-chave com SEO, marca d'água, padrões de envio, playlists, trailer, e o caminho até a monetização. Entregue tudo preenchido em blocos pra copiar.
- Arte do canal (foto, capa, marca d'água) no **mesmo estilo dos vídeos**; descrição, palavras-chave e tags falam do estilo real (tag que não bate conta como spam).
- Capa: título e personagens só na faixa central, nada de texto pequeno. E-mail de contato só o de parcerias, nunca o pessoal.
- Palavras-chave do canal conferidas no autocompletar da busca do YouTube. Deixe **desmarcado** "Desativar anúncios com base em interesses"; ligue dublagem automática, clipes e melhoria de vídeo e áudio; verificação por SMS; marcação de produtos só depois da monetização.

## Passo 7: 48 h depois, métricas
Isto alimenta o Passo 0,5 do próximo vídeo: não é opcional. Quando o vídeo passar de 48 h no ar, leia os números dele (logada no canal, pela API ou pelos prints) antes de fazer o próximo. Veja `referencias/metricas.md`. Peça um print da retenção, o CSV, ou acesso à API com as credenciais DELA. `python ../../motor/tools/metricas.py` liga cada queda à fala e à imagem daquele segundo e escreve em `aprendizados/` o que mudar no próximo.
