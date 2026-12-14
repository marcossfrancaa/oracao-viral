# Estilo visual (canal de oração adulto)

Referência: os canais de oração que mais crescem usam fotos cinematográficas realistas, luz dourada de nascer do sol, natureza (montanhas, campos, mar, caminhos), cruz, Bíblia, família orando, anjo luminoso. Nada de desenho infantil.

## Regras dos prompts
- Sempre **em inglês**, mesmo com o vídeo em outro idioma.
- Nunca escreva proporção de tela no texto do prompt (o `imagens.py` manda o formato vertical como parâmetro).
- `estilo` igual em todas as cenas (luz, cor, lente, clima); o `imagens.py` junta ao prompt.
- Cada pessoa que aparece mais de uma vez tem uma descrição fixa em `personagens` (idade, cabelo, roupa) e as cenas dela apontam `ref` pra primeira cena onde ela aparece.
- Descreva a cena com o principal **no centro** e céu ou espaço livre no alto (é onde ficam título e legenda).
- O `imagens.py` acrescenta sozinho: sem texto, sem letras, sem marca d'água, sem logo, sem moldura.
- Pessoas da região do público (ex.: família brasileira pra vídeo em português, família americana pra inglês dos EUA).
- Evite mãos muito em destaque (a IA erra dedos). Prefira mãos juntas, de longe ou segurando algo.

## O que cada parte pede
| parte | imagens que funcionam |
|---|---|
| gancho | paisagem enorme com sol explodindo, raios de luz, alguém de costas olhando o horizonte |
| salmo / palavra | Bíblia aberta na luz, pastor e ovelhas, caminho, águas calmas |
| medo / vale | caminho escuro com névoa e luz no fim |
| proteção | anjo luminoso diante de uma casa, mãos sobre a família |
| família / casa | família orando de mãos dadas, casa acolhedora no fim de tarde |
| vitória / fé | braços abertos no topo do monte, nascer do sol |
| final | cruz no alto do monte acima das nuvens |

## Checklist de cada imagem (o Claude abre e confere)
1. Mostra o que a cena pede?
2. Zero texto, letra, marca d'água ou logo?
3. Mãos e rostos normais (5 dedos, olhos alinhados)?
4. Mesmo rosto da `ref`?
5. Principal e rostos no meio da imagem: nada importante no terço de cima (texto do vídeo), no último quarto de baixo (interface do TikTok/Shorts) nem na borda direita (botões)?
6. Mesma luz e cor das outras cenas?
Qualquer "não": `python ../../motor/tools/imagens.py --so <id>` e confira de novo.

## Movimento
Cada cena tem `mov`: zoom_in, zoom_out, pan_dir, pan_esq, sobe, desce. Alterne; nunca duas cenas seguidas com o mesmo. `foco` [x, y] (0-1) diz pra onde o zoom vai. `raios` (0-1) liga a luz em feixes; `cor_luz` muda a cor dela.

## Capa e vídeo deitado
- **A cena 1 é a capa** (o primeiro quadro aparece no feed e no perfil). Faça dela a imagem mais bonita do vídeo: luz forte, sujeito claro no centro, espaço livre no alto pro texto da capa.
- **Vídeo deitado (16:9)**: as imagens saem deitadas (o `imagens.py` pede no formato certo pela API; o formato nunca vai escrito no prompt). O assunto no centro, com o terço de cima livre pro título e a faixa de baixo livre pra legenda. Não use a imagem em pé cortada: gere de novo deitada.
