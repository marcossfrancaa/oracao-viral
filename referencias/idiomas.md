# Qualquer idioma

Pra viralizar fora do Brasil, o vídeo inteiro muda de idioma: pesquisa, roteiro, voz, legenda, título, palavra final e hashtags. As imagens e os prompts continuam em inglês.

## Voz por idioma
- **ElevenLabs `eleven_v3`**: a mesma voz (inclusive a clonada) fala 70+ idiomas. Escreva a fala no idioma; as marcações de emoção ficam em inglês.
- **Kokoro (grátis, no PC)**: em `falas.json` ponha `lingua_kokoro` e a `voz` da reserva.

| idioma | lingua_kokoro | vozes boas pra oração |
|---|---|---|
| português BR | pt-br | pm_santa, pm_alex, pf_dora |
| inglês EUA | en-us | am_michael, am_adam, af_heart, af_bella |
| inglês UK | en-gb | bm_george, bf_emma |
| espanhol | es | em_alex, ef_dora |
| francês | fr-fr | ff_siwis |
| italiano | it | im_nicola, if_sara |
| hindi | hi | hm_omega, hf_alpha |
| japonês | ja | jm_kumo, jf_alpha |
| chinês | cmn | zm_yunjian, zf_xiaoxiao |

- **Chatterbox (grátis, no PC, com a voz da pessoa clonada)**: 23 idiomas, entre eles pt, en, es, fr, it, de, hi, ja, zh, ko. Usa o `lingua` do `falas.json`. Veja `referencias/vozes.md`.
- **Edge (grátis, online)**: mais de 100 idiomas. `"motor": "edge", "voz": "es-MX-JorgeNeural"` (lista: `edge-tts --list-voices`).

## Palavra final e saudação
| idioma | saudação | palavra final | "siga" (exemplo) |
|---|---|---|---|
| português | BOM DIA | AMÉM | SIGA PRA ORAR |
| inglês | GOOD MORNING | AMEN | FOLLOW TO PRAY |
| espanhol | BUENOS DÍAS | AMÉN | SÍGUEME PARA ORAR |
| francês | BONJOUR | AMEN | ABONNE-TOI POUR PRIER |
| italiano | BUONGIORNO | AMEN | SEGUIMI PER PREGARE |
| alemão | GUTEN MORGEN | AMEN | FOLGE ZUM BETEN |
| tagalo | MAGANDANG UMAGA | AMEN | SUNDAN PARA MANALANGIN |

## Textos bíblicos
Use uma tradução de domínio público ou escreva a oração com suas palavras. Domínio público: inglês **KJV** (King James) e **WEB** (World English Bible); espanhol **Reina-Valera 1909**; português **Almeida Revista e Corrigida de 1911** (a ARC atual e a NVI têm direitos). Na dúvida, parafraseie.

## Fontes
A fonte padrão (Lilita One) só tem letras latinas. Para outros alfabetos baixe uma **Noto** (OFL, pode redistribuir) em `motor/film/fonts/` e ponha o nome em `falas.json` → `"fonte"`: NotoSansDevanagari (hindi), NotoSansJP (japonês), NotoSansSC (chinês), NotoSansArabic, NotoSansHebrew, NotoSansKR.

## Idiomas sem espaço (japonês, chinês)
A legenda karaokê quebra por palavras. Nesses idiomas, na `legenda` separe os trechos com espaço onde a pessoa pausaria (2-6 caracteres por trecho).

## Pesquisa
`outliers.py "<termo no idioma>" --pais <XX> --idioma <yy>`. Ex.: `"oración de la mañana" --pais MX --idioma es`. Use os termos que o público digita, não a tradução do português.
