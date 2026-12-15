# O que mudou

A versão é a data (ano.mês.dia). Antes de cada vídeo, rode `python atualizar.py` (na pasta da skill): ele compara com o GitHub e mostra o que mudou aqui.

## 2026.12.15.2
- **Título e capa modelados dos virais:** antes de escrever o título, pegar os títulos e as capas dos virais da pesquisa, anotar a emoção e o molde que fazem clicar e escrever o nosso com o mesmo sentido e gatilho, com palavras nossas. Nunca cópia: nem o título com uma palavra trocada, nem 4 palavras seguidas iguais, nem a mesma capa. IA pode gerar versões a partir do molde, nunca "reescreva este título". Em `referencias/postagem-seo.md` e no Passo 6.

## 2026.12.15.1
- **Subnicho validado antes do canal:** canal novo (ou mudança de nicho) escolhe um subnicho estreito (ex.: "oração da manhã", "salmos pra dormir") e só segue se tiver pelo menos 3 vídeos de canais sem o criador aparecendo, com 1 milhão de views ou mais no último ano. Seção 0 nova em `referencias/canal-youtube.md`.
- **Outlier só de canal parecido:** vídeo em que o pregador ou criador aparece e é conhecido não conta como prova de tema. Passo 1 e `pesquisa-outliers.md`.
- **Transcrição do vencedor:** ler a transcrição dos melhores pra marcar em que segundo entra cada parte e copiar o ritmo, nunca o texto.
- **Meta de 30 vídeos e seguir a onda:** não trocar de nicho antes de uns 30 vídeos; quando um pega, os próximos 3 a 5 no mesmo assunto. Passo 0,5 e `canal-youtube.md`.

## 2026.12.14.1
- **Zona segura única pro TikTok e o YouTube Shorts:** todo texto em pé fica entre x 120..900 e y 240..1420 (antes x 80..920, y 300..1500, que deixava texto na faixa do título do Shorts e na coluna dos botões). Medidas do modelo oficial do TikTok e da interface do Shorts; vale a mais apertada das duas. O `medir.py` confere a zona nova.
- **Legenda grande:** legenda em pé com letra 100 e mínimo 88 (deitado 84 e mínimo 76), pedaços de até 14 letras; se não cabe numa linha, vai em 2 linhas em vez de diminuir. Nova meta "legenda grande" no `medir.py`.
- **AMÉM e "siga" não tampam mais rosto:** antes ficavam no meio da tela, onde fica o sujeito da imagem. Agora vão pra faixa de cima, junto do título, e o `imagens.py` põe em todo prompt "rostos e sujeito no meio, terço de cima com fundo limpo".
- **Medir 100% antes de entregar:** regra escrita no SKILL.md.

## 2026.12.13.11
- **Conferência do loop corrigida:** o `medir.py` comparava o último quadro com um "primeiro quadro" tirado do filtro de 10 quadros por segundo, que nem sempre é o primeiro do arquivo, e no vídeo deitado ainda espremia a imagem em pé. O loop dava diferença falsa (ex.: 14,8 num vídeo que emenda certinho, quando a diferença real era 0,5). Agora pega o primeiro e o último quadro reais, na proporção do vídeo.

## 2026.12.13.10
- **Sempre o master na postagem** (regra de monetização): suba o vídeo do `render/` como saiu, 1080x1920 ou 1920x1080 a 60 quadros por segundo; nunca versão comprimida ou reduzida pra caber em limite de envio. Novo `confere_envio.py` confere com ffprobe resolução, quadros e metadados antes de postar ("PODE POSTAR" ou "NÃO POSTE"), e o `medir.py` ganhou a meta "qualidade master". Se a ferramenta de envio não aceitar o master, quem escolhe o arquivo é a pessoa.
- **Personagem fixo do canal** (opcional): na primeira vez a skill pergunta se o canal tem uma pessoa fixa. Se tiver, cria um arquivo de elenco na pasta da pessoa, fora da skill (descrição visual em inglês, foto de referência do rosto, estilo, voz por motor, jeito de falar). O `imagens.py` põe a descrição no prompt das cenas dela e manda a foto de referência pra manter o mesmo rosto; o `voice.py` usa a voz guardada. A oração e as cenas continuam mudando. Formato em `referencias/elenco.md`.

## 2026.12.13.9
- **Metadados limpos (passo fixo):** o `render.py` entrega todo vídeo e a capa/thumb sem nome de programa, data, codificador ou EXIF (`-map_metadata -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact`, e o vídeo principal passa por uma limpeza no fim). Novo `limpa.py` pra limpar qualquer arquivo que saiu de outro jeito, e o `medir.py` ganhou a meta "metadados limpos" (confere com ffprobe).
- **Pergunta de conteúdo alterado/sintético ao postar:** fica em **Não** por padrão; **Sim** só quando o vídeo parece real (voz clonada de pessoa real, cena realista, pessoa real dizendo o que não disse), como diz o YouTube. Imagem ilustrativa ou estilizada é Não; cena fotorrealista que passe por real é Sim.

## 2026.12.13.8

- Voz em inglês (ou outro idioma): a Kokoro lia sempre com pronúncia de português. Agora segue a `"lingua"` do roteiro e avisa se a voz escolhida for de outro idioma.
- Busca de palavras-chave (`seo.py`): pesquisa no idioma e no país do roteiro (inglês = EUA), não mais sempre Brasil/português. Se a busca for bloqueada, avisa em vez de voltar vazia calada.
- Capa: número fica com a palavra dele ("SALMO 23" / "DA SUA MANHÃ").
- Nada trava: sem acesso ao Studio e sem prints (ou num teste), a análise de 48 h é pulada com um aviso de uma linha, sem parar pra perguntar; se a atualização falhar ou não tiver internet, avisa e segue com a versão daqui.
- Legenda: as palavras não grudam mais ("Threeguys"). O contorno das letras comia o espaço entre elas; agora o espaço conta o contorno.
- Capa (primeiro título): texto maior em até 3 linhas por grupo de sentido, nunca com número, artigo ou preposição sozinho no fim da linha; cada linha no maior tamanho que cabe.
- Loop: o vídeo vai sempre até o fim da volta pro começo. Antes, se o áudio fosse mais curto (mix.wav velho), o fim era cortado e o vídeo não emendava; agora completa com silêncio e avisa pra rodar o sound.py de novo.
- Depois de postar: pôr o vídeo na playlist do tema (no YouTube não é automático); a skill diz qual ou entrega nome e descrição de uma nova.
- Postagem: título = gancho + o termo que as pessoas buscam; hashtags específicas do formato (nada de #shorts, #funny, #viral); tags só do que está no vídeo, com o tema em palavras de busca; responder sempre a pergunta de conteúdo alterado/IA (cartoon = Não; voz clonada de pessoa real ou cena realista = Sim).

## 2026.12.13.7

- Canal do YouTube: arte do canal (foto, capa, marca d'água) no mesmo estilo dos vídeos; descrição, palavras-chave e tags falando do estilo real (tag que não bate conta como spam).
- Capa do canal: título e personagens só na faixa central, nada de texto pequeno. E-mail de contato só o de parcerias, nunca o pessoal.
- Palavras-chave do canal conferidas no autocompletar da busca do YouTube, trocando as que quase ninguém busca.
- Configurações: "Desativar anúncios com base em interesses" desmarcado (marcado derruba a receita); dublagem automática, clipes e melhoria de vídeo e áudio ligados; verificação por SMS; marcação de produtos só depois da monetização.
- Hashtags no YouTube: 1 ou 2 fixas do nicho + 1 que muda a cada vídeo. Descrição com CTA de inscrição e link da playlist.

## 2026.12.13.6

- Depois de postar: a skill entrega o primeiro comentário pronto (pergunta do CTA, no idioma do canal, nunca repetida) e o checklist: comentar, fixar, curtir o comentário, curtir o vídeo, responder os primeiros.
- YouTube: visibilidade sempre Pública (nunca "Não listado"), também nos padrões de envio.
- Revisão do canal (checklist em `referencias/canal-youtube.md`): nome, @, foto, capa no celular, descrição e 15 palavras-chave no idioma do público, "não é para crianças", nada de outro nicho, padrões de envio (tags do nicho, categoria, idioma, descrição com inscrição, CTA e até 3 hashtags), playlists e trailer.

## 2026.12.13.5

- Vídeo final agora sai a 60 quadros por segundo (antes 30), com o mesmo motor em Python. Movimento mais liso, sem trocar nada no resto. `--fps 30` continua valendo pra PC fraco; `--rapido` segue em 15.
- Funções de animação (chegada com pulo, mola, sorteio) e de áudio (volume, gravação do wav) reescritas do nosso jeito; textos e licença revisados.

## 2026.12.13.4
- **Amostra da voz por link**: `motor/tools/amostra_voz.py` recebe o link de um vídeo (YouTube, TikTok, Instagram, Kwai...) ou um arquivo, baixa o áudio, separa a voz da música, procura no vídeo inteiro os trechos em que a pessoa fala sozinha e limpa e salva o melhor em `amostras/minha_voz.wav` pro Chatterbox. Avisa quando não acha trecho bom.
- Só clona a voz de quem usa a skill ou de quem autorizou: a skill pergunta antes, e o script só roda com `--autorizado`.

## 2026.12.13.3
- **Voz clonada grátis (Chatterbox)**: novo motor `chatterbox` no `voice.py`. Clona a voz de quem usa com uma amostra de 10 a 20 s, roda no PC, 23 idiomas (português incluído), emoção por fala (`"emocao"`, ou a marcação `[softly]`, `[warm]`, `[excited]`). Licença MIT: pode monetizar. Configuração em `referencias/vozes.md` e no `.env.exemplo`.
- A amostra da voz fica em `amostras/`, que não sobe pro GitHub. ElevenLabs e Kokoro continuam como opções; sem o Chatterbox instalado, usa a `reserva`.
- ElevenLabs agora usa o idioma do `falas.json` (antes era sempre português).

## 2026.12.13.2
- **Analisar os vídeos já postados antes de cada vídeo novo (obrigatório)**: novo Passo 0,5. Logada no canal, a IA lê os gráficos de todos os vídeos postados há mais de 48 h (retenção, assistiram x deslizaram, duração média, cliques na capa, comentários); sem acesso, pede os prints. O próximo vídeo sai melhor pra aquele nicho e aquele público.
- **Painel do canal**: `motor/tools/metricas.py --canal` lista os vídeos com 48 h ou mais, com os números de cada um, aponta o melhor e o pior e anota em `aprendizados/<nicho>.md`. A API agora pede também "YouTube Data API v3" (só leitura).
- A postagem e a semana em lote usam o que a análise mostrou (títulos, capas e horário do público).

## 2026.12.13
- **Volume por plataforma**: sai um vídeo pra cada lugar (TikTok -11, YouTube -14, Instagram -13, Facebook -13, Kwai -11 LUFS), com limitador e medido de novo. O áudio não sai mais baixo.
- **Vídeo deitado (16:9)** além do Short em pé: `"tela": "horizontal"` no `falas.json` ou `TELA=horizontal` na frente dos comandos. As imagens saem deitadas também.
- **Legenda e título sempre inteiros na tela**, nos dois formatos; o `medir.py` confere a zona segura de cada formato.
- **Capa = primeiro quadro**: o título da capa (`"capa"` no `falas.json`) aparece inteiro no 0 s. Sai `render/capa.png`; deitado também `render/thumb.jpg` (1280x720). O `medir.py` confere.
- **Postagem com SEO**: `motor/tools/seo.py` (buscas reais do YouTube + tags dos vídeos que bombam) e `referencias/postagem-seo.md`.
- **Canal do YouTube**: `referencias/canal-youtube.md` (montar o canal inteiro e deixar pronto pra monetizar).
- **Atualização**: `atualizar.py`, `VERSAO` e este arquivo.

## Antes
- Primeira versão: imagens de IA, qualquer idioma, formato livre, 1 minuto, métricas.
