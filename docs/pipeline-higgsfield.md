# Pipeline Higgsfield — do 3D ao vídeo real

Objetivo: manter a engine de scroll exatamente como está (capítulos, legendas, régua de pavimentos, dia→noite) e trocar **apenas a fonte visual**: em vez da câmera Three.js, sequências de frames extraídas de clipes gerados no Higgsfield a partir dos renders oficiais.

## 1. Inputs

- Renders oficiais em alta resolução (já em `prototipos/braz-tower/img/`, 1920px).
- Para melhor resultado, pedir à incorporadora os renders originais sem compressão (ou o modelo 3D — ver "Alternativa" no fim).

## 2. Gerar os clipes no Higgsfield

Usar **image-to-video** com controle de câmera (WAN Camera Control / Cinema Studio), sempre partindo de um render como primeiro frame — nunca text-to-video puro, para o prédio continuar sendo o prédio real.

| Capítulo | Imagem de partida | Movimento de câmera (prompt) | Duração |
|---|---|---|---|
| Chegada | fotomontagem.webp | slow aerial dolly-in toward the tower, golden hour | 6–8 s |
| Fachada | fachada-03.webp | crane up along the facade, tilt up, steady | 6–8 s |
| Pavimentos | fachada-01.webp | slow pull back + subtle orbit, locked exposure | 5–6 s |
| Interior | living-01.webp | slow lateral dolly through the living room | 6–8 s |
| Vista | rooftop-dia.webp | slow pan toward the horizon at sunset | 5–6 s |
| Noite | rooftop-noite.webp | slow pull back revealing the lit tower at night | 6–8 s |

Dicas de consistência entre clipes:
- Exportar o **último frame** de um clipe e usá-lo como imagem inicial do seguinte quando houver continuidade.
- Repetir no prompt o mesmo "look" (golden hour, lens, grade) em todos os clipes.
- Gerar 2–3 variações por capítulo e escolher a melhor; movimentos lentos sofrem menos com artefatos.

## 3. Extrair frames

```bash
# 12 fps é suficiente para scrubbing suave; 1600px para desktop
ffmpeg -i cap1_chegada.mp4 -vf "fps=12,scale=1600:-2" -quality 80 frames/cap1/f_%04d.webp

# versão mobile (opcional)
ffmpeg -i cap1_chegada.mp4 -vf "fps=10,scale=1100:-2" -quality 75 frames-mobile/cap1/f_%04d.webp
```

## 4. Integração na engine

Substituir a chamada `rig(t)` + `renderer.render()` por um **canvas 2D com scrubbing**:

1. Um `manifest.json`: `[{id:"chegada", t0:0.00, t1:0.16, n:84, path:"frames/cap1/"}, ...]`
2. Para o `t` atual: achar o capítulo, calcular `local = (t-t0)/(t1-t0)`, desenhar o frame `floor(local*(n-1))` no canvas (cover, centralizado).
3. Pré-carregar o capítulo atual + o seguinte (Image objects); descartar os distantes.
4. Overlays, régua, capítulos e lightbox permanecem idênticos.

A escolha de pavimento no modo vídeo: ou um clipe de interior único (andar-tipo) com a legenda/altura dinâmicas, ou um híbrido — exterior em vídeo, interior/vista em 3D (o melhor dos dois).

## 5. Orçamento de peso

- 6 capítulos × ~7 s × 12 fps ≈ **500 frames**; a 60–90 KB ≈ **30–45 MB** — alto.
- Metas: **< 15 MB desktop, < 8 MB mobile**. Como chegar lá: 10 fps nos capítulos lentos, 1280px no desktop se aceitável, carregar capítulos sob demanda (só o que o scroll alcançou + 1), AVIF em vez de WebP onde o suporte permitir.

## 6. Checklist de validação

- [ ] Scrubbing suave para frente e para trás (sem saltos visíveis)
- [ ] Primeiro paint rápido (capítulo 1 pré-carregado, resto lazy)
- [ ] Mobile 4G: tour completo sem travar
- [ ] Transições entre capítulos sem "pulo" de enquadramento
- [ ] Legendas sincronizadas com os novos tempos

## Alternativa que vale perseguir

Se a construtora fornecer o **modelo 3D** (Revit/SketchUp → glTF), o modo 3D atual passa a usar o prédio real em vez da volumetria aproximada — interatividade total (andar por andar de verdade) sem custo de geração de vídeo. O Higgsfield segue valendo para os momentos cinematográficos (abertura, encerramento).

## Regra aprendida na produção (28/11)

**O movimento de câmera nunca pode revelar o que o frame inicial não mostra.** O modelo só preserva o que está na imagem de partida; tudo que entra em quadro depois é inventado (foi assim que o 1º clipe noturno ganhou uma torre genérica com spire). Quando o capítulo pedir um enquadramento que não existe nos renders, gere primeiro a imagem desse enquadramento com um modelo de edição fiel (ex.: fachada oficial convertida para noite com Seedream, ~1,5 crédito) e só então anime a partir dela.

## Lição: engine de scroll a 144Hz (28/11/2026)
- Sprites de 10 quadros empilhados (1920×10800) viram texturas de ~80MB na GPU: o primeiro desenho de cada um trava o frame. Em monitores 144Hz (orçamento de 6,9ms/frame) isso é visível mesmo quando gravações a 30fps parecem lisas.
- Solução definitiva: **1 arquivo .webp por quadro** (`site/f/capN/f_NNN.webp`, ~165KB), carregados por prioridade de distância do ponto do scroll (6 em paralelo) e decodificados com `Image.decode()`. Medido no hardware real: zero quedas >50ms nas rajadas, contra +11 do motor de sprites.
- Scrollytelling precisa de `history.scrollRestoration='manual'` + `scrollTo(0,0)` no load — a restauração de scroll do navegador quebra o carregamento priorizado e deixa o loader pendurado.
- Fallback de quadro ausente deve procurar na linha do tempo GLOBAL (capítulos vizinhos), nunca só dentro do capítulo atual, senão salto largo = tela preta.
- Extração dos quadros: SEMPRE direto do MP4 original (`ffmpeg -vf fps=10 -c:v libwebp -quality 90 -preset photo`), nunca recortando de sprites já comprimidos — a compressão dupla come nitidez.
- Upgrade de nitidez (29/11): upscale 2K via `upscale_video` (ByteDance, preset `aigc`) custou ~2,4 créditos por 6s — resolveu inclusive o cap2 720p por ~3 créditos (vs 128 de regeneração). Dois tiers no site: `f/` 1920 supersampled do master 2K (padrão) e `f2k/` 2560 nativo para telas com largura efetiva ≥2200px; o motor escolhe no load e cai para `f/` sozinho se o host não tiver o tier 2K.
