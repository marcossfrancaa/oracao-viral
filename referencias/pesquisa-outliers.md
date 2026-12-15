# Pesquisa de outliers (aplicada a vídeos de oração)

**Outlier** = vídeo com views muito acima do tamanho do canal (5x os inscritos ou mais). Ele prova que a ESTRUTURA funcionou, não o canal grande.

**Só conta outlier de canal parecido com o nosso:** sem o criador aparecendo, no mesmo tipo de vídeo (oração ou mensagem narrada com imagens). Se quem aparece é conhecido ou o canal vive da imagem da pessoa, a view veio dela, não do tema: descarte. O mesmo vale pra review e vlog quando o nosso vídeo é história ou animação.

## Onde procurar
- **EUA primeiro** (a tendência chega lá antes): termos do idioma do público + "shorts". Ex.: inglês = "morning prayer", "psalm 91 prayer", "God is telling you", "prayer for my family"; espanhol = "oración de la mañana", "salmo 91"; português = "oração da manhã", "salmo 91".
- **No idioma do vídeo**: os mesmos temas no país do público, pra ver o que já chegou e o que ainda não tem. Veja `idiomas.md`.
- YouTube (filtro Shorts, últimos 3 meses, ordenar por visualizações), TikTok (busca + aba Vídeos) e Instagram Reels.
- Com `YOUTUBE_API_KEY`: `python ../../motor/tools/outliers.py "termo" --pais US --idioma en` e depois `--pais BR --idioma pt`.

## O que anotar de cada outlier (só estrutura)
| campo | exemplo |
|---|---|
| formato | qual dos `formatos.md` (oração guiada, salmo, recado, desafio de dias...) |
| gancho 0-2 s | a primeira frase e a primeira imagem ("se chegou até você...", "não passe") |
| promessa | o que vai acontecer se a pessoa continuar assistindo |
| partes | como divide o vídeo (títulos no alto, versículos, pedidos; contagem só se o vencedor usa) |
| imagens | o que mostra (paisagem, família, anjo, cruz) e quanto tempo fica em cada uma |
| voz | homem/mulher, calma ou intensa, com ou sem música |
| final | volta pro começo (loop) |
| CTA | uma palavra no comentário |
| duração e ritmo | duração do viral (a nossa é sempre 1 minuto), quantos cortes em 10 s |

## Ler a transcrição do vencedor
Pegue a transcrição dos 1 ou 2 melhores (vidIQ `vidiq_video_transcript`, ou "Mostrar transcrição" na descrição do vídeo no YouTube) e marque em que segundo entra cada parte da tabela acima. É assim que se copia o **ritmo** (quanto tempo de gancho, quando vem a virada, quando fecha), não o texto. Nunca cole a transcrição no roteiro nem peça a uma IA pra "reescrever" ela: escreva uma situação nova. Olhe também a capa e o título do vencedor pra ver o que fez clicar, e faça os seus diferentes (capa copiada parece cópia pro algoritmo e pro público).

Depois escolha a estrutura que mais se repete entre os vencedores e escreva uma situação NOVA nela. Nunca copie texto, imagem, voz ou música.
