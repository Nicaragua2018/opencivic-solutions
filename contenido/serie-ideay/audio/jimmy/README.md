# Voz de Jimmy — sketch UCA «Yo me quería jalar»

Voz clonada de Jimmy Guevara (Higgsfield `seed_audio`, elemento `ceb5674b…`). Textos aprobados por Jimmy (dic-2026).
Limpieza: highpass 70 Hz, recorte de silencios, loudnorm −16 LUFS.

| # | Frase | s |
|---|---|---|
| 1 | Desde la UCA, les informo. Las remesas ya representan más de una cuarta parte del PIB de Nicaragua. Es decir… | 8.8 |
| 2 | Bro… mejor te consigo una beca de estudio. | 3.9 |
| 3 | Para que seás freelancer, trabajés en remoto o vendás por internet. Ganás en dólares… sin jalarte. | 8.6 |
| 4 | Oro puro, bro. Lo que aprendés, nadie te lo quita. | 5.0 |
| 5 | ¡Ideay! | 0.6 |
| 6 | Mucha gente no se va porque quiere, sino porque aquí no ve futuro. La remesa ayuda… pero lo que necesitamos es poder quedarnos. | 13.1 |

⚠️ El dato «más de una cuarta parte del PIB» sigue marcado [VERIFICAR] con el BCN antes de publicar.

## Short v2 (reportero)
- `7-desde-la-uca-30.wav` — «Desde la UCA, les informo. Las remesas ya superan el treinta por ciento del PIB de Nicaragua. Es decir…» (8,3 s). Dato: estimación BID 2025 (~30 %); el BCN dejó de publicar en 2025.
- `8-habla-pues.wav` — «¡Habla, pues!» (2,1 s).
- `9-estudiar-emprender.wav` — «Ok, pero tratemos de estudiar y emprender, aunque sea en internet.» (5,3 s, short v3).

## v5 (regeneradas)
`v5-1-desde-la-uca.wav`, `v5-3-habla-pues.wav`, `v5-10-estudiar-emprender.wav`: Higgsfield `text2speech_v2`, variante `seed_speech`, con la voz clonada de Jimmy (elemento `ceb5674b-…`). Reemplazan las tomas de `seed_audio`, que salían con banda limitada (sonido apagado/robótico) y un corte al final de la línea 1. «UCA» se escribe «la Uca» en el texto para que se pronuncie *u-ka*.
