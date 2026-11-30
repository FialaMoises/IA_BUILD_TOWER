# IA Build Tower — como este repositório trabalha

Tours imobiliários em que o scroll controla a câmera: um plano-sequência da rua até o anoitecer, gerado no Higgsfield a partir dos renders oficiais, percorrido quadro a quadro no navegador. Operação freelance da **Fiala IA** (Moisés). Tudo em português.

## A equipe (`.claude/agents/`)

| agente | faz | gasta crédito? |
|---|---|---|
| **diretor** | lê plantas, renders e book; escreve `briefing.md`, `roteiro.md`/`.json` e entrega o **storyboard.html** para aprovação | não |
| **checador** | levanta e audita os fatos (`fatos.md`): tipologias, metragens, lazer, autoria, avisos legais | não |
| **produtor-video** | keyframes, rascunhos, finais e upscales no Higgsfield | **sim** |
| **editor-quadros** | extrai os 4 tiers de quadros e confere as emendas | não |
| **desenvolvedor** | integra no site (`site/`), motor de scroll, legendas, página do apartamento | não |
| **tester** | mede fluidez, quadros faltando, abertura e erros, sempre contra a versão anterior | não |
| **validador-design** | prints de cada legenda em desktop/celular/2K; reprova sobreposição, imagem inventada, emenda visível | não |
| **publicador** | gera o `gh-pages`, entrega o comando de push e confere o site no ar | não |

Subagentes não chamam outros subagentes: **a sessão principal coordena**, chamando um agente por vez (ou em paralelo quando independentes, como tester + validador-design + checador).

## O fluxo de um empreendimento

```
insumos ─▶ checador (fatos) ─▶ diretor (briefing + roteiro + orçamento)
                                    │
                           ◆ G1: Moisés aprova roteiro e orçamento
                                    │
            produtor-video: keyframes ─◆ G2 ─▶ rascunhos ─◆ G3 (cada trecho) ─▶ finais + upscale
                                    │
                    editor-quadros (tiers + emendas) ─▶ desenvolvedor (integra)
                                    │
             tester  ∥  validador-design  ∥  checador (auditoria de textos)
                                    │  (reprovou → volta ao agente responsável)
                    publicador ─◆ G4: Moisés faz o push ─▶ publicador confere no ar
```

**Portões (◆) — só o Moisés libera:**
- **G1** o **storyboard** (`projetos/<slug>/storyboard.html`): câmera, cards, emendas e total de créditos estimado.
- **G2** keyframes (antes de animar qualquer coisa).
- **G3** cada rascunho de vídeo, antes do final pago.
- **G4** o push (o ambiente remoto não tem permissão; ele roda no terminal dele).

Nenhum agente gasta crédito fora de G2/G3, nem publica sem tester e validador aprovados.

## Pastas

```
projetos/<slug>/
  insumos/        plantas, renders, book (não versionar arquivos > 20 MB)
  briefing.md     diretor
  fatos.md        checador
  roteiro.md      diretor — contrato entre todos os agentes (+ roteiro.json)
  storyboard.html diretor — visor do filme para aprovação (ferramentas/storyboard.py)
  producao.md     produtor-video — log de jobs e créditos
  qa/             relatórios de tester, validador-design e checador
site/             o site publicado (index.html, apartamento.html, config.js, f/ f2k/ fm/ fq/, img/)
ferramentas/      storyboard.py (diretor), bench.py (tester), emendas.py e extrair_quadros.sh (editor)
docs/             lições de pipeline
```

## Regras que custaram caro aprender
- Finalizar rascunho (`draft_job_id`) cobra tarifa cheia: **128 cr** por 8 s. Final = geração direta 720p (56 cr) + upscale `aigc` 2K (~3 cr).
- Toda emenda tem `start_image` **e** `end_image`; sem âncora final o modelo inventa o destino.
- Nunca nomes de lugar ambíguos no prompt ("Nazaré" virou Portugal). Descreva visualmente.
- Conferir o **último quadro** de todo vídeo gerado contra a âncora final antes de aprovar.
- Painel do navegador oculto = animação a 1 qps: medição de desempenho só com o painel visível ou com `ferramentas/bench.py`.

## Projeto ativo
**Braz Tower Residence** (Leal Moreira + MMI, Av. Brás de Aguiar, Belém) — `projetos/braz-tower/`. Site: https://fialamoises.github.io/IA_BUILD_TOWER/ (protótipo não oficial, sem contrato com a incorporadora).
