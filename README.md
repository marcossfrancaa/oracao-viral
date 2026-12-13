# oracao-viral

Skill pro Claude criar Shorts, Reels e TikToks **de oração** de 1 minuto, no estilo cinematográfico adulto dos canais que mais crescem: imagens realistas feitas por IA com luz dourada, movimento lento, título no alto, legenda karaokê, "AMÉM" no fim. **Em qualquer idioma.**

É uma adaptação da [shorts-virais](https://github.com/marcossfrancaa/shorts-virais), com o mesmo método: pesquisar o vídeo que estourou, copiar a estrutura, conferir metas antes de entregar e aprender com as métricas.

## O que ela faz
1. Pergunta o que é o vídeo (salmo, oração da manhã, pela família, recado, desafio...), o idioma e o canal.
2. Pesquisa os vídeos de oração que estouraram naquele idioma e escolhe o **formato** que combina com o pedido (`referencias/formatos.md`). Contagem de dias só quando o pedido ou a pesquisa pedem.
3. Escreve o roteiro de 1 minuto no idioma do público.
4. Grava a voz com emoção: ElevenLabs (sua voz), Chatterbox (sua voz clonada grátis no PC) ou grátis (Kokoro / Edge).
5. **A IA gera as imagens** a partir dos prompts da skill, e o Claude confere cada uma (texto, mãos, rosto, enquadramento) e refaz a que falhar.
6. Monta, mixa e confere as metas (`medir.py`): 1 minuto, imagem nova a cada 2-3,5 s, texto na zona segura, voz sem pressa, palavra final, loop.
7. Entrega o pacote de postagem com SEO (título, descrição, tags e até 5 hashtags pesquisadas) no idioma. **Não posta nada sozinha.**
8. Depois de 48 h, lê as métricas e anota o que mudar no próximo. **Antes de cada vídeo novo** analisa os vídeos do canal postados há mais de 48 h (logada no canal, pela API com `motor/tools/metricas.py --canal`, ou pelos prints) e faz o próximo melhor pra aquele público.

## Imagens por IA
Qualquer uma destas serve:
- uma ferramenta de imagem conectada ao Claude;
- `GEMINI_API_KEY` no `.env` (gera sozinho e repete o mesmo rosto entre cenas);
- `OPENAI_API_KEY` no `.env`;
- nenhuma: a skill entrega `imagens/PROMPTS.md`, um prompt por cena, pra colar no gerador que você já usa e salvar com o nome da cena.

## Formatos, capa e plataformas
- **Short em pé** (1080x1920) ou **vídeo normal deitado** (1920x1080): `"tela"` no `falas.json`, ou `TELA=horizontal` na frente do comando.
- **Volume certo pra cada plataforma**: sai um vídeo pra TikTok, YouTube, Instagram... (lista em `"plataformas"`), cada um no volume dela.
- Legenda sempre inteira dentro da tela nos dois formatos.
- **Capa = primeiro quadro**, já com o texto da capa (`"capa"` no `falas.json`): sai `render/capa.png`, e no vídeo deitado também `render/thumb.jpg` (1280x720).

## Postar com SEO e montar o canal
- `seo.py "termo"` mostra o que as pessoas digitam na busca do YouTube e, com `YOUTUBE_API_KEY`, as tags dos vídeos que bombam. Com isso a skill faz título, descrição, tags e até 5 hashtags de cada vídeo (`referencias/postagem-seo.md`).
- `referencias/canal-youtube.md`: montar o canal inteiro (nome, descrição, palavras-chave, banner, playlists, padrões de envio) com foco em monetizar.

## Sempre na versão nova
A skill é atualizada sempre. Antes de cada vídeo ela roda `python atualizar.py`, que compara o arquivo `VERSAO` com o do GitHub e mostra o que mudou (`CHANGELOG.md`). `python atualizar.py --atualiza` baixa a nova (git pull, ou o zip por cima) sem mexer no seu `.env`, em `aprendizados/` e em `projetos/`.

## Instalar
1. Baixe: **Code > Download ZIP** (ou `git clone`).
2. Python 3.10+ e ffmpeg. Depois: `pip install -r requirements.txt`
3. Copie `.env.exemplo` para `.env` e preencha só o que for usar. O `.env` nunca sobe pro GitHub.
4. Coloque a pasta nas skills do Claude (Claude Code: `~/.claude/skills/oracao-viral`) e peça: "faz um vídeo de oração do Salmo 91 em espanhol".

Na primeira vez com a voz grátis, ela baixa o modelo Kokoro (~350 MB).

## Testar os exemplos
```
cd projetos/salmo23-pt
python ../../motor/tools/imagens.py --provedor teste
python ../../motor/tools/voice.py
python ../../motor/tools/sound.py
python ../../motor/tools/render.py
python ../../motor/tools/medir.py
```
Deitado: `TELA=horizontal` na frente de `imagens.py`, `render.py` e `medir.py`.
`--provedor teste` faz imagens provisórias em código, só pra testar a montagem. Pra o vídeo de verdade, use uma IA de imagem. `projetos/salmo23-en` é o mesmo vídeo em inglês (KJV, domínio público).

## Licenças
- Código: MIT (veja `LICENSE`).
- Fonte Lilita One: SIL OFL 1.1.
- Voz Kokoro-82M: Apache 2.0. Chatterbox (Resemble AI): MIT. Vozes da ElevenLabs seguem o plano da sua conta.
- Imagens geradas: seguem os termos do gerador que você usar.
