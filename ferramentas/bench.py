#!/usr/bin/env python3
"""Benchmark do tour por scroll (usado pelo agente tester).

Mede, com Playwright + Chrome, um scroll automático pelo filme inteiro:
quadros por segundo, travadas (>50 ms), % do tempo com quadro faltando
(aviso 'carregando capítulo' aceso), tempo de abertura e erros de console.

Uso:
  python ferramentas/bench.py URL [--perfil desktop|celular|2k|todos] [--mbps 40] [--seg 20]
  python ferramentas/bench.py http://127.0.0.1:8765/index.html --perfil todos

Servidor local: cd site && python -m http.server 8765 --bind 127.0.0.1
Requisitos: pip install playwright && python -m playwright install chromium

ATENÇÃO: navegador headless sem GPU desenha no processador — os qps absolutos
ficam abaixo do aparelho real. Compare SEMPRE contra a linha de base
(commit anterior rodado na mesma máquina), nunca contra números absolutos.
"""
import argparse, json, sys
from playwright.sync_api import sync_playwright

PERFIS = {
    'desktop': dict(viewport={'width': 1888, 'height': 902}, device_scale_factor=1),
    'celular': dict(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True),
    '2k':      dict(viewport={'width': 2560, 'height': 1440}, device_scale_factor=1),
}

MEDIR = """async(dur)=>{
  const m=document.documentElement.scrollHeight-innerHeight;
  const buf=document.getElementById('buf');
  let last=performance.now(),run=true,frames=0,bufOn=0,dts=[];
  function tick(ts){if(!run)return;dts.push(ts-last);last=ts;frames++;
    if(buf&&buf.classList.contains('on'))bufOn++;requestAnimationFrame(tick);}
  requestAnimationFrame(tick);
  const t0=performance.now();
  await new Promise(res=>{function step(){const p=Math.min(1,(performance.now()-t0)/dur);
    window.scrollTo(0,p*m);if(p<1)setTimeout(step,16);else res();}step();});
  await new Promise(r=>setTimeout(r,1000));run=false;
  dts.sort((a,b)=>a-b);const q=x=>+dts[Math.floor(dts.length*x)].toFixed(1);
  return {qps:Math.round(frames/(dur/1000+1)),p95_ms:q(.95),p99_ms:q(.99),
          travadas_50ms:dts.filter(d=>d>50).length,quadro_faltando_pct:+(bufOn/frames*100).toFixed(1)};
}"""

def rodar(url, perfil, mbps, seg):
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox'])
        ctx = b.new_context(**PERFIS[perfil])
        pg = ctx.new_page()
        erros = []
        pg.on('pageerror', lambda e: erros.append('JS: ' + str(e)[:200]))
        pg.on('console', lambda m: m.type == 'error' and erros.append(m.text[:200]))
        falhas = []
        pg.on('response', lambda r: r.status >= 400 and falhas.append(f'{r.status} {r.url}'))
        cdp = ctx.new_cdp_session(pg)
        cdp.send('Network.enable')
        cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 40,
                 'downloadThroughput': mbps * 1e6 / 8, 'uploadThroughput': 10e6 / 8})
        pg.goto(url, wait_until='domcontentloaded')
        t_nav = pg.evaluate('performance.now()')
        pg.wait_for_function("document.getElementById('loader').classList.contains('hide')", timeout=60000)
        abertura = (pg.evaluate('performance.now()') - t_nav) / 1000
        pg.wait_for_timeout(1500)
        r = pg.evaluate(MEDIR, seg * 1000)
        r.update(perfil=perfil, abertura_s=round(abertura, 2),
                 erros_console=[e for e in erros if '404' not in e][:5],
                 respostas_4xx_5xx=falhas[:10])
        b.close()
        return r

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('url')
    ap.add_argument('--perfil', default='todos', choices=list(PERFIS) + ['todos'])
    ap.add_argument('--mbps', type=float, default=40)
    ap.add_argument('--seg', type=int, default=20)
    a = ap.parse_args()
    perfis = list(PERFIS) if a.perfil == 'todos' else [a.perfil]
    res = [rodar(a.url, pf, a.mbps, a.seg) for pf in perfis]
    print(json.dumps(res, ensure_ascii=False, indent=2))
