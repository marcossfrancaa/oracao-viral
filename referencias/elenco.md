# Personagem fixo do canal (opcional)

Canal de oração com a mesma pessoa em todo vídeo (quem ora, uma família, uma avó, um pastor) cria
reconhecimento: quem assiste vê o rosto e já sabe que é do canal. A skill guarda isso num arquivo de elenco e
reusa em todo vídeo. **O que fica igual:** quem aparece (descrição visual, foto de referência do rosto,
estilo das imagens, voz, jeito de falar). **O que muda a cada vídeo:** a oração, a história e as cenas.

Sem elenco, nada muda: cada vídeo cria as pessoas dele, como sempre.

## Onde fica
Na pasta da pessoa, **fora da skill e fora de qualquer repositório**. Exemplo: `~/canais/<canal>/elenco.json`
(a foto de referência ao lado, `~/canais/<canal>/rosto-ana.png`). O `.gitignore` da skill ignora `elenco/` e
`elenco*.json`. Cada vídeo aponta pra ele com `"elenco": "~/canais/meu-canal/elenco.json"` no `falas.json` (ou
`ELENCO=...` no `.env`).

## Primeira vez no canal
Pergunte uma vez: "o canal tem uma pessoa fixa?". Se sim, monte o elenco com ela, gere a primeira imagem do
personagem, confira o rosto e guarde essa imagem como `referencia`. Nos próximos vídeos, só leia o arquivo.

## Formato
```json
{
  "canal": "Nome do canal",
  "lingua": "pt",
  "motor": "eleven",
  "estilo": "soft cinematic painting, warm golden light, gentle film grain",
  "personagens": {
    "narr": {
      "papel": "narradora",
      "vozes": {
        "eleven": {"voice_id_env": "ELEVENLABS_VOICE_ID", "modelo": "eleven_v3"},
        "kokoro": {"voz": "pf_dora", "velocidade": 0.95}
      },
      "jeito_de_falar": "Calma, perto de quem ouve, frases curtas."
    },
    "ana": {
      "nome": "Ana",
      "papel": "quem ora",
      "visual": "a woman in her sixties with short silver hair, kind brown eyes, light blue cardigan, small wooden cross necklace",
      "referencia": "rosto-ana.png",
      "jeito_de_falar": "Ora como avó: carinhosa, chama quem assiste de 'meu filho'."
    }
  }
}
```

- A chave (`"ana"`) é o mesmo nome usado em `"quem"` nas cenas do `cenas.json` e nas falas.
- `visual` (em inglês, sem proporção): entra sozinho no prompt de toda cena em que ela está em `quem`.
- `referencia`: imagem do rosto; vai pras cenas sem `ref`, pra IA de imagem (o Gemini aceita) manter o mesmo
  rosto de um vídeo pro outro. Caminho relativo conta a partir da pasta do elenco.
- `estilo`: vale quando o `cenas.json` não tiver um.
- `vozes`: uma por motor, no formato de `"vozes"` do `falas.json`; o Kokoro guardado vira a reserva. **Nada de
  chave de API, voice ID ou amostra de voz dentro do arquivo** (o ElevenLabs usa o nome da variável do `.env`).
- O `cenas.json` e o `falas.json` mandam: o que eles já definirem vale no lugar do elenco.
- Imagem fotorrealista de pessoa que passe por real muda a resposta da pergunta de conteúdo alterado na
  postagem (veja `postagem-seo.md`, seção 7).
