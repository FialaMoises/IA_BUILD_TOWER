# IA Build Tower

Tours imobiliários interativos em que **o scroll controla a câmera** — o cliente percorre o empreendimento como num vídeo: chegada, fachada, escolha do pavimento, interior e vista, terminando num anoitecer com a cidade acesa. Construído com Three.js (3D em tempo real no navegador), com arquitetura pronta para evoluir para clipes de vídeo gerados por IA (Higgsfield).

## Demos publicadas

| Demo | Descrição | Link |
|---|---|---|
| Torre Aurora | Protótipo genérico (white-label), prédio fictício | https://claude.ai/artifact/WYi4hrma3Gv3yVAKWNM7ka |
| Braz Tower Residence | Estudo não oficial com volumetria e renders do empreendimento real (Leal Moreira/MMI) | https://claude.ai/artifact/SpvfskQn5J6tBcbiBG1EHS |

## Estrutura

```
prototipos/
  torre-aurora/index.html    # protótipo white-label (tudo em um arquivo)
  braz-tower/
    index.html               # estudo Braz Tower
    img/                     # renders oficiais de divulgação (11 imagens)
docs/
  pipeline-higgsfield.md     # como evoluir do 3D para vídeo real (Higgsfield)
```

## Como rodar localmente

Qualquer servidor estático serve (Three.js e fontes vêm de CDN, então precisa de internet):

```bash
cd prototipos/braz-tower
python -m http.server 8080
# abrir http://localhost:8080
```

Abrir o `index.html` direto no navegador (file://) também funciona.

## Como a engine funciona

Tudo vive em um único `index.html` por protótipo:

1. **Scroll → progresso**: a página tem 800vh de altura; o scroll vira um valor `t` de 0 a 1, suavizado com interpolação (inércia de vídeo).
2. **Rig de câmera por keyframes**: uma lista de waypoints `{t, posição, alvo, fov}`; a câmera interpola entre eles. Os waypoints do interior dependem do pavimento selecionado.
3. **Capítulos e overlays**: cada legenda HTML tem janela `[data-start, data-end]` em `t`, com fade; navegação por capítulos à esquerda.
4. **Régua de pavimentos**: lista clicável que muda o andar em exibição — reposiciona o apartamento, o destaque na fachada e a altura da vista.
5. **Dia → noite**: o mesmo `t` interpola céu, sol, fog e luzes; janelas e rooftop acendem no final.
6. **Cards de render**: em cada capítulo, um card mostra a imagem oficial correspondente e abre um lightbox com a galeria.

## Roadmap

- [ ] **Modo vídeo (Higgsfield)**: trocar a câmera 3D por sequências de frames geradas por IA — ver `docs/pipeline-higgsfield.md`
- [ ] **Template parametrizável**: extrair dados do empreendimento (nome, pavimentos, tipologias, textos, imagens) para um JSON, para replicar por cliente sem tocar no código
- [ ] **CTA real**: formulário/WhatsApp de vendas no lugar do botão demonstrativo
- [ ] **Hospedagem própria** (domínio do cliente) e métricas de engajamento por capítulo

## Avisos

O estudo do Braz Tower é um **protótipo não oficial**, sem vínculo com a Leal Moreira ou a MMI Incorporações. A volumetria é aproximada e as imagens em `prototipos/braz-tower/img/` são material público de divulgação (© Leal Moreira / MMI), usadas apenas como referência de estudo — **uso comercial requer autorização da incorporadora**.
