#!/usr/bin/env python3
"""Gera o storyboard visual do roteiro (entregável do diretor para o portão G1).

Uma página HTML única, sem dependências: visor com a linha do tempo arrastável
mostrando a câmera percorrendo o filme, os cards de texto onde vão aparecer,
cada trecho com âncoras, câmera, status e a medida de cada emenda.

Uso:
  python ferramentas/storyboard.py projetos/<slug>/roteiro.json \
      --quadros site/fq --saida projetos/<slug>/storyboard.html

--quadros: pasta com uma subpasta por trecho (id do roteiro) contendo f_NNN.webp.
           Antes de existir vídeo, aponte para projetos/<slug>/keyframes/ com
           <id>/f_001.webp (início) e <id>/f_002.webp (fim) — o visor mostra as
           âncoras e a descrição da câmera.
Requisitos: pip install pillow numpy
"""
import argparse, base64, io, json, os, html
import numpy as np
from PIL import Image

LARG = 400  # largura das miniaturas embutidas


def thumb(p):
    im = Image.open(p).convert('RGB')
    im = im.resize((LARG, round(im.height * LARG / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'WEBP', quality=50, method=4)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()


def cinza(p):
    return np.asarray(Image.open(p).convert('L').resize((320, 180)), dtype=np.int16)


def emenda(pasta, a, b):
    """razão entre a diferença na emenda e o passo normal entre quadros vizinhos"""
    fa = sorted(f for f in os.listdir(os.path.join(pasta, a)) if f.endswith('.webp'))
    fb = sorted(f for f in os.listdir(os.path.join(pasta, b)) if f.endswith('.webp'))
    if len(fa) < 4 or len(fb) < 4:
        return None
    A = lambda i: cinza(os.path.join(pasta, a, fa[i]))
    B = lambda i: cinza(os.path.join(pasta, b, fb[i]))
    passos = [np.abs(A(-k - 1) - A(-k)).mean() for k in (1, 2, 3)] + \
             [np.abs(B(k) - B(k + 1)).mean() for k in (0, 1, 2)]
    d = float(np.abs(A(-1) - B(0)).mean())
    return round(d / max(float(np.median(passos)), 0.5), 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('roteiro')
    ap.add_argument('--quadros', required=True)
    ap.add_argument('--saida', required=True)
    a = ap.parse_args()
    r = json.load(open(a.roteiro, encoding='utf-8'))

    frames, t, total = [], 0, sum(s['quadros'] for s in r['trechos'])
    for s in r['trechos']:
        pasta = os.path.join(a.quadros, s['id'])
        arqs = sorted(f for f in os.listdir(pasta) if f.endswith('.webp')) if os.path.isdir(pasta) else []
        s['t0'] = round(t / total, 4)
        t += s['quadros']
        s['t1'] = round(t / total, 4)
        s['f0'] = len(frames)
        # um quadro de imagem para cada quadro do roteiro (repete as âncoras se só houver keyframes)
        imgs = [thumb(os.path.join(pasta, f)) for f in arqs] if arqs else []
        for i in range(s['quadros']):
            frames.append(imgs[min(len(imgs) - 1, round(i * (len(imgs) - 1) / max(1, s['quadros'] - 1)))] if imgs else '')
        s['ini_img'] = imgs[0] if imgs else ''
        s['fim_img'] = imgs[-1] if imgs else ''
    for s, n in zip(r['trechos'], r['trechos'][1:]):
        try:
            s['emenda'] = emenda(a.quadros, s['id'], n['id'])
        except Exception:
            s['emenda'] = None

    dados = json.dumps({'r': r, 'frames': frames, 'qps': r.get('qps', 10)}, ensure_ascii=False)
    out = MODELO.replace('/*DADOS*/', dados).replace('{{TITULO}}', html.escape(r['projeto']))
    os.makedirs(os.path.dirname(a.saida) or '.', exist_ok=True)
    open(a.saida, 'w', encoding='utf-8').write(out)
    print(f"{a.saida}: {len(frames)} quadros, {len(out)/1e6:.1f} MB")


MODELO = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Storyboard · {{TITULO}}</title>
<style>
:root{--papel:#eef1f3;--tinta:#1c2733;--suave:#5b6774;--linha:#d3d9de;--cartao:#fff;
--ambar:#c47a2c;--ok:#2f7d5b;--pend:#b7791f;--rep:#b23a3a;--ponte:#7d8aa0}
*{box-sizing:border-box}
body{margin:0;background:var(--papel);color:var(--tinta);font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 24px 64px}
h1,h2,h3{font-family:Georgia,"Times New Roman",serif;font-weight:400;margin:0}
h1{font-size:30px;line-height:1.15}
header p{margin:6px 0 0;color:var(--suave)}
.meta{display:flex;gap:28px;flex-wrap:wrap;margin:18px 0 22px;padding:14px 0;border-top:1px solid var(--linha);border-bottom:1px solid var(--linha)}
.meta div b{display:block;font-size:20px;font-family:Georgia,serif;font-weight:400}
.meta div{color:var(--suave);font-size:13px}
/* visor */
.visor{position:relative;aspect-ratio:16/9;background:var(--tinta);border-radius:6px;overflow:hidden}
.visor img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.visor .vazio{position:absolute;inset:0;display:grid;place-items:center;color:#c9d1d9;padding:40px;text-align:center}
.visor [hidden]{display:none!important}
.card{position:absolute;max-width:34%;padding:10px 13px;border-radius:6px;background:rgba(20,26,33,.72);color:#f2f2f2;font-size:12px;line-height:1.4;transition:opacity .15s}
.card h3{font-size:16px;margin-bottom:3px}
.card small{display:block;margin-top:5px;color:#e0b07a;font-size:11px}
.card.esquerda{left:3%;bottom:7%}.card.direita{right:3%;bottom:7%}
.card.centro{left:50%;top:44%;transform:translate(-50%,-50%);text-align:center;background:rgba(20,26,33,.45);max-width:56%}
.card.centro h3{font-size:30px}
.rotulo{position:absolute;left:14px;top:12px;color:#fff;font-size:13px;text-shadow:0 1px 3px rgba(0,0,0,.7)}
.camera{margin:12px 0 0;min-height:46px;color:var(--tinta)}
.camera b{font-family:Georgia,serif;font-weight:400;font-size:17px;margin-right:8px}
/* linha do tempo */
.trilha{position:relative;margin-top:14px;user-select:none;touch-action:none;cursor:pointer}
.bandas{display:flex;height:34px;border-radius:4px;overflow:hidden}
.banda{position:relative;border-right:2px solid var(--papel);background:#c3ccd5;font-size:11px;color:var(--tinta);padding:9px 6px;white-space:nowrap;overflow:hidden}
.banda.ponte{background:repeating-linear-gradient(135deg,#d7dde3 0 6px,#c9d1d8 6px 12px)}
.banda.pendente{box-shadow:inset 0 -4px 0 var(--pend)}.banda.reprovado{box-shadow:inset 0 -4px 0 var(--rep)}
.emenda{position:absolute;top:-6px;width:10px;height:10px;border-radius:50%;transform:translateX(-50%);border:2px solid var(--papel)}
.pista{position:relative;height:12px;margin-top:5px}
.pista span{position:absolute;height:100%;border-radius:3px;background:var(--ambar);opacity:.75}
.pista.dir span{background:#4f6f8f}
.lbl{font-size:11px;color:var(--suave);margin-top:2px}
.cabeca{position:absolute;top:-8px;bottom:-40px;width:2px;background:var(--tinta);pointer-events:none}
.ctl{display:flex;align-items:center;gap:14px;margin-top:40px;color:var(--suave);font-size:13px}
button{font:inherit;padding:7px 14px;border-radius:5px;border:1px solid var(--tinta);background:var(--tinta);color:#fff;cursor:pointer}
button:focus-visible,.trilha:focus-visible{outline:3px solid var(--ambar);outline-offset:2px}
/* trechos */
h2{font-size:22px;margin:44px 0 14px}
.trecho{display:grid;grid-template-columns:200px 200px 1fr;gap:16px;padding:16px 0;border-top:1px solid var(--linha);align-items:start}
.trecho figure{margin:0}.trecho figure img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:4px;background:#ccd}
.trecho figcaption{font-size:12px;color:var(--suave);margin-top:4px}
.trecho h3{font-size:19px}.trecho .sub{color:var(--suave);font-size:13px;margin:2px 0 8px}
.estado{display:inline-block;font-size:12px;padding:1px 8px;border-radius:10px;color:#fff;margin-left:8px;vertical-align:3px}
.estado.ok{background:var(--ok)}.estado.pendente{background:var(--pend)}.estado.reprovado{background:var(--rep)}
.nota{margin-top:8px;padding:8px 10px;border-left:3px solid var(--pend);background:#fbf6ec;font-size:14px}
.reprovado .nota{border-color:var(--rep);background:#fbeeee}
.em{font-size:13px;margin-top:8px;color:var(--suave)}
table{width:100%;border-collapse:collapse;font-size:14px}td,th{text-align:left;padding:8px 10px;border-top:1px solid var(--linha);vertical-align:top}th{color:var(--suave);font-weight:500}
@media(max-width:760px){.trecho{grid-template-columns:1fr 1fr}.trecho>div{grid-column:1/-1}.card{max-width:46%;font-size:11px}.card h3{font-size:13px}.card.centro h3{font-size:20px}}
</style></head><body><div class="wrap">
<header><h1 id="t"></h1><p id="v"></p></header>
<div class="meta" id="meta"></div>
<div class="visor" id="visor"><img id="img" alt=""><div class="vazio" id="vazio" hidden>Sem imagem deste trecho ainda — veja a descrição da câmera abaixo.</div><div class="rotulo" id="rot"></div></div>
<p class="camera" id="cam"></p>
<div class="trilha" id="trilha" tabindex="0" role="slider" aria-label="Linha do tempo do filme" aria-valuemin="0" aria-valuemax="100">
  <div class="bandas" id="bandas"></div>
  <div class="pista" id="pE"></div><div class="lbl">cards à esquerda e centrais</div>
  <div class="pista dir" id="pD"></div><div class="lbl">cards à direita</div>
  <div class="cabeca" id="cab"></div>
</div>
<div class="ctl"><button id="play">▶ Assistir</button><span id="tc"></span><span>Arraste a linha do tempo ou use ← →</span></div>
<h2>Trechos e emendas</h2><div id="lista"></div>
<h2>Estrutura do site</h2><table id="site"></table>
</div>
<script>
const D=/*DADOS*/;
const R=D.r,F=D.frames,N=F.length,T=R.trechos;
const $=id=>document.getElementById(id);
$('t').textContent='Roteiro · '+R.projeto;
$('v').textContent=(R.cliente||'')+' — '+(R.versao||'');
const seg=N/D.qps;
const pend=T.filter(s=>s.status!=='ok').length;
$('meta').innerHTML=[['Duração',Math.round(seg)+' s'],['Quadros',N],['Trechos',T.length],['Cards',R.legendas.length],
 ['Pendências',pend],['Créditos',(R.custos&&R.custos.gasto)||'—']].map(([a,b])=>`<div>${a}<b>${b}</b></div>`).join('');
const cor=x=>x==null?'#9aa5b1':x<=1.5?'var(--ok)':x<=2.5?'var(--pend)':'var(--rep)';
const veredito=x=>x==null?'sem medida':x<=1.5?'contínua':x<=2.5?'pulo leve':'corte visível';
// bandas
$('bandas').innerHTML=T.map(s=>`<div class="banda ${s.tipo} ${s.status}" style="flex:${s.quadros}" title="${s.nome}">${s.tipo==='ponte'?'':s.nome}</div>`).join('');
T.slice(0,-1).forEach(s=>{const e=document.createElement('div');e.className='emenda';e.style.left=(s.t1*100)+'%';e.style.background=cor(s.emenda);e.title='Emenda '+s.nome+': '+veredito(s.emenda)+(s.emenda!=null?' ('+s.emenda+'×)':'');$('trilha').appendChild(e);});
const pista=(id,f)=>$(id).innerHTML=R.legendas.filter(f).map(l=>{const a=Math.max(0,l.ini),b=Math.min(1,l.fim);return `<span style="left:${a*100}%;width:${(b-a)*100}%" title="${l.titulo}"></span>`}).join('');
pista('pE',l=>l.lado!=='direita');pista('pD',l=>l.lado==='direita');
// cards no visor
const cards=R.legendas.map(l=>{const d=document.createElement('div');d.className='card '+l.lado;d.innerHTML=`<h3>${l.titulo}</h3>${l.texto||''}${l.ref&&l.ref!=='—'?`<small>fatos ${l.ref}</small>`:''}`;$('visor').appendChild(d);return d;});
function win(t,a,b){const f=.03,s=x=>Math.min(1,Math.max(0,x));return Math.min(s((t-a)/f),s((b-t)/f));}
let pos=0,tocando=null;
function mostra(g){
  pos=Math.max(0,Math.min(N-1,g));const t=pos/(N-1);
  const s=T.find(x=>pos>=x.f0&&pos<x.f0+x.quadros)||T[T.length-1];
  if(F[pos]){$('img').src=F[pos];$('img').hidden=false;$('vazio').hidden=true;}else{$('img').hidden=true;$('vazio').hidden=false;}
  $('rot').textContent=(s.tipo==='ponte'?'ponte · ':'')+s.nome;
  $('cam').innerHTML=`<b>${s.nome}</b>${s.camera}`;
  cards.forEach((c,i)=>{const o=win(t,R.legendas[i].ini,R.legendas[i].fim);c.style.opacity=o;c.style.visibility=o>.01?'visible':'hidden';});
  $('cab').style.left=(t*100)+'%';
  const sec=pos/D.qps;$('tc').textContent=`${Math.floor(sec/60)}:${String(Math.floor(sec%60)).padStart(2,'0')} · quadro ${pos+1}/${N} · scroll ${(t*100).toFixed(1)}%`;
  $('trilha').setAttribute('aria-valuenow',Math.round(t*100));
}
function deX(x){const r=$('bandas').getBoundingClientRect();mostra(Math.round((x-r.left)/r.width*(N-1)));}
let arrasta=false;
$('trilha').addEventListener('pointerdown',e=>{arrasta=true;parar();$('trilha').setPointerCapture(e.pointerId);deX(e.clientX);});
$('trilha').addEventListener('pointermove',e=>{if(arrasta)deX(e.clientX);});
$('trilha').addEventListener('pointerup',()=>arrasta=false);
$('trilha').addEventListener('keydown',e=>{if(e.key==='ArrowRight'){mostra(pos+(e.shiftKey?10:1));e.preventDefault();}if(e.key==='ArrowLeft'){mostra(pos-(e.shiftKey?10:1));e.preventDefault();}});
function parar(){if(tocando){clearInterval(tocando);tocando=null;$('play').textContent='▶ Assistir';}}
$('play').onclick=()=>{if(tocando)return parar();if(pos>=N-1)mostra(0);$('play').textContent='❚❚ Pausar';tocando=setInterval(()=>{if(pos>=N-1)return parar();mostra(pos+1);},1000/D.qps);};
// lista de trechos
$('lista').innerHTML=T.map((s,i)=>{const n=T[i+1];return `<div class="trecho ${s.status}">
<figure>${s.ini_img?`<img src="${s.ini_img}" alt="">`:'<img alt="">'}<figcaption>Início: ${s.inicio}</figcaption></figure>
<figure>${s.fim_img?`<img src="${s.fim_img}" alt="">`:'<img alt="">'}<figcaption>Fim: ${s.fim}</figcaption></figure>
<div><h3>${i+1}. ${s.nome}<span class="estado ${s.status}">${s.status}</span></h3>
<div class="sub">${s.tipo==='ponte'?'Ponte':'Capítulo'} · ${s.quadros/D.qps} s · ${s.quadros} quadros · scroll ${(s.t0*100).toFixed(1)}–${(s.t1*100).toFixed(1)}%</div>
${s.camera}${s.nota?`<div class="nota">${s.nota}</div>`:''}
${n?`<div class="em"><span style="color:${cor(s.emenda)}">●</span> Emenda com ${n.nome}: ${veredito(s.emenda)}${s.emenda!=null?' — '+s.emenda+'× o passo normal':''}</div>`:''}
</div></div>`}).join('');
$('site').innerHTML='<tr><th>Página</th><th>O que tem</th></tr>'+R.site.map(p=>`<tr><td>${p.pagina}</td><td>${p.conteudo}</td></tr>`).join('')+
 (R.custos?`<tr><td>Créditos</td><td>Gasto: ${R.custos.gasto} · Pendente: ${R.custos.pendente}</td></tr>`:'');
mostra(0);
</script></body></html>"""

if __name__ == '__main__':
    main()
