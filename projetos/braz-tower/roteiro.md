# Roteiro — Braz Tower Residence (estado em 30/11/2026)

Plano-sequência de 620 quadros (~62 s a 10 qps), scroll de `1400svh`. Site: tour (`index.html`) + apartamento com seletor 102 m² / Studio (`apartamento.html`).

## Linha do tempo

| # | id | tipo | quadros | t0–t1 | início (âncora) | fim (âncora) | câmera | legendas (janela · fato) |
|---|---|---|---|---|---|---|---|---|
| 1 | pano1 | capítulo "Chegada" | 80 | 0.000–0.129 | K1 rua sob mangueiras | K2 casarão + torre | dolly frontal pela avenida | hero (−0.1–0.095 · F01) · Localização + mapa (0.032–0.118 · F02, F03) |
| 2 | pano2 | capítulo "Casarão" | 80 | 0.129–0.258 | K2 | K3 piscina | sobe colado ao casarão, passa o telhado, desce ao deck | O casarão continua (0.155–0.245 · F10) |
| 3 | pano3 | capítulo "Lazer" | 80 | 0.258–0.387 | K3 | K4 fachada em contra-plongée | avança sobre a piscina e escala a fachada | Do embasamento ao rooftop + botão do apto (0.296–0.378 · F08, F09) · Tipologias (0.304–0.380 · F05–F07) |
| 4 | entrada | capítulo "Entrada" | 80 | 0.387–0.516 | K4 | 1º quadro de cap4 | atravessa a varanda e entra na sala | A caminho de casa (0.398–0.505 · F07) |
| 5 | cap4 | capítulo "Living" | 80 | 0.516–0.645 | render living 102 m² | — | travelling lateral na sala | Living do tipo de 102 m² (0.528–0.635 · F07, F09) |
| 6 | ponteb | ponte | 40 | 0.645–0.710 | último quadro de cap4 | 1º quadro de cap5 | sai da sala para a cobertura | — |
| 7 | cap5 | capítulo "Vista" | 60 | 0.710–0.806 | render rooftop dia | — | lounge do rooftop até a baía | Lazer e conveniência (0.722–0.804 · F10, F11) · O fim de tarde (0.715–0.798) |
| 8 | pontec | ponte | 40 | 0.806–0.871 | último quadro de cap5 | 1º quadro de cap6 | timelapse dia → noite | — |
| 9 | cap6 | capítulo "Noite" | 80 | 0.871–1.000 | fachada noturna | — | afasta revelando a torre acesa | Anoitece na Braz + Agendar visita (0.878–1.01) |

## Pendências (primeira tarefa da equipe)

Medidas com `ferramentas/emendas.py` em 30/11 (razão = emenda ÷ passo normal entre quadros; ≤ 1,5× é contínuo):

| emenda | razão | diagnóstico | responsável | custo |
|---|---|---|---|---|
| entrada → cap4 | **5,6×** | mesma sala, zoom diferente: os 0,14 s finais do clipe (onde está a âncora) ficaram fora da extração | editor-quadros: reextrair com o quadro final | 0 cr |
| ponteb → cap5 | **3,3×** | **reprovar a ponte**: termina numa vila europeia de morro (o prompt dizia "Nazaré" → Portugal) e ignora a âncora final | produtor-video: refazer sem nome de lugar, 6 s; ou diretor decide remover a ponte | ~30 cr ou 0 |
| cap4 → ponteb | 2,2× | pulo leve | editor-quadros: verificar após corrigir as acima | 0 |
| cap5 → pontec | 2,2× | pulo leve | editor-quadros | 0 |
| pontec → cap6 | 1,8× | aceitável | — | — |

Outras pendências: WhatsApp real em `site/config.js` (aguarda número do Moisés); ajuste fino dos hotspots da planta Studio; teste em celular real após o motor C3.
