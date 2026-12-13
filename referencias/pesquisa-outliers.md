# Pesquisa de outliers (aplicada a vídeos de oração)

**Outlier** = vídeo com views muito acima do tamanho do canal (5x os inscritos ou mais). Ele prova que a ESTRUTURA funcionou, não o canal grande.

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

Depois escolha a estrutura que mais se repete entre os vencedores e escreva uma situação NOVA nela. Nunca copie texto, imagem, voz ou música.
