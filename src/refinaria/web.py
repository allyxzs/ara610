"""Interface-objeto do ARA 610: uma refinaria — tanques, tubulações, válvulas."""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 610 · Transformador de Dados</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#14171b;color:#e8e3d5;
font-family:Georgia,'Times New Roman',serif}
.parede{max-width:1180px;margin:0 auto;padding:26px 20px 40px;
background:repeating-linear-gradient(0deg,#1d2126 0 46px,#191d22 46px 48px),
repeating-linear-gradient(90deg,#1d2126 0 92px,#191d22 92px 94px);min-height:100vh}
.placa{display:inline-block;background:linear-gradient(180deg,#f2b544,#c98a1e);
color:#241a05;padding:10px 22px;border:3px solid #6e4d0d;border-radius:4px;
box-shadow:inset 0 0 0 2px #ffe1a0,0 4px 0 #000}
h1{margin:0;font-size:30px;letter-spacing:1px;text-transform:uppercase}
.slogan{font-style:italic;color:#c9d1d9;margin:10px 2px 20px}
.refinaria{display:grid;grid-template-columns:1fr 74px 1fr;gap:0;align-items:stretch}
.tanque{background:linear-gradient(90deg,#39424d,#57636f 18%,#39424d 55%,#2b323a);
border:3px solid #10131a;border-radius:26px;padding:18px 20px;position:relative;
box-shadow:inset 0 14px 0 #ffffff22,inset 0 -18px 0 #00000055}
.tanque h2{margin:0 0 8px;font-size:15px;letter-spacing:3px;text-transform:uppercase;color:#ffd97a}
.tanque::before,.tanque::after{content:"";position:absolute;left:14px;right:14px;height:8px;
background:repeating-linear-gradient(90deg,#10131a 0 6px,transparent 6px 34px);opacity:.55}
.tanque::before{top:8px}.tanque::after{bottom:8px}
textarea{width:100%;height:230px;background:#101820;color:#b7e3c0;border:2px solid #10131a;
border-radius:8px;padding:10px;font-family:ui-monospace,Menlo,monospace;font-size:12.5px}
.tubos{display:flex;flex-direction:column;justify-content:space-evenly;align-items:center;padding:20px 0}
.tubo{width:74px;height:26px;background:linear-gradient(180deg,#8b949e,#454e59 55%,#232a32);
border-top:3px solid #10131a;border-bottom:3px solid #10131a;position:relative}
.tubo::after{content:"";position:absolute;inset:8px 0;background:#f2b544;opacity:.0;transition:opacity .3s}
body.fluxo .tubo::after{opacity:.85}
.valvula{width:58px;height:58px;border-radius:50%;border:7px solid #b03a2e;position:relative;
background:transparent;cursor:pointer;padding:0}
.valvula::before,.valvula::after{content:"";position:absolute;background:#b03a2e;left:50%;top:2px;
width:7px;height:40px;margin-left:-3.5px}
.valvula::after{transform:rotate(90deg)}
body.fluxo .valvula{animation:gira 1.2s linear}
@keyframes gira{to{transform:rotate(360deg)}}
button.abrir{background:linear-gradient(180deg,#f2b544,#c98a1e);border:3px solid #6e4d0d;
color:#241a05;font-family:inherit;font-weight:bold;font-size:16px;padding:11px 20px;
border-radius:6px;cursor:pointer;box-shadow:0 4px 0 #000}
button.abrir:active{transform:translateY(3px);box-shadow:0 1px 0 #000}
.manometros{display:flex;gap:14px;flex-wrap:wrap;margin:20px 0}
.mano{width:128px;height:128px;border-radius:50%;background:radial-gradient(circle at 50% 42%,#fdf6e3,#e5d9b8);
border:8px solid #454e59;color:#241a05;text-align:center;padding-top:30px;position:relative;
box-shadow:inset 0 0 0 3px #10131a,0 4px 0 #000}
.mano b{display:block;font-size:27px}.mano span{font-size:10.5px;letter-spacing:1px;text-transform:uppercase}
.mano i{position:absolute;left:50%;bottom:50%;width:3px;height:40px;background:#b03a2e;
transform-origin:bottom;transform:rotate(-38deg)}
table{border-collapse:collapse;width:100%;font-family:ui-monospace,monospace;font-size:13px}
th,td{border:1px solid #10131a;padding:6px 9px;text-align:left;background:#141a20}
th{background:#f2b544;color:#241a05}
.etapas{font-family:ui-monospace,monospace;font-size:13px;line-height:1.9;color:#c9d1d9}
.etapas b{color:#ffd97a}
.rodape{margin-top:22px;color:#8b949e;font-size:13px;font-style:italic}
@media(max-width:820px){.refinaria{grid-template-columns:1fr}.tubos{flex-direction:row;padding:8px}}
</style></head><body><div class="parede">
<div class="placa"><h1>ARA 610 · Refinaria de Dados</h1></div>
<p class="slogan">Transformador de Dados — ETL visual de planilhas, APIs e bancos,
refinado na sua máquina. Nada sai daqui: demo e testes são 100% offline.</p>

<div class="manometros">
<div class="mano"><i></i><b id="m-entrada">–</b><span>linhas brutas</span></div>
<div class="mano"><i style="transform:rotate(10deg)"></i><b id="m-saida">–</b><span>tanques finais</span></div>
<div class="mano"><i style="transform:rotate(42deg)"></i><b id="m-total">–</b><span>total refinado</span></div>
<div class="mano"><i style="transform:rotate(-8deg)"></i><b id="m-pedidos">–</b><span>pedidos</span></div>
</div>

<div class="refinaria">
<section class="tanque"><h2>Tanque bruto · CSV</h2>
<textarea id="csv" spellcheck="false"></textarea>
<h2 style="margin-top:14px">Válvulas · pipeline JSON</h2>
<textarea id="pipeline" style="height:170px" spellcheck="false"></textarea></section>
<div class="tubos"><div class="tubo"></div>
<button class="valvula" id="girar" title="Abrir as válvulas" aria-label="Abrir as válvulas"></button>
<div class="tubo"></div><div class="tubo"></div></div>
<section class="tanque"><h2>Tanque refinado</h2>
<button class="abrir" id="abrir">Abrir as válvulas</button>
<div id="resultado" style="margin-top:14px"></div>
<h2 style="margin-top:16px">Pressão por etapa</h2>
<div class="etapas" id="etapas">—</div></section>
</div>
<p class="rodape">Campos sensíveis são mascarados (a•••@exemplo.com, ••••1234).
Integração externa real só com URL/credencial que você indicar explicitamente —
nunca na demo.</p>
</div>
<script>
const $=id=>document.getElementById(id);
async function carregar(){
  const d=await (await fetch('/api/demo')).json();
  $('csv').value=d.csv; $('pipeline').value=JSON.stringify(d.pipeline,null,1);
  mostrar(d.resultado);
}
function mostrar(r){
  $('m-entrada').textContent=r.entrada;
  $('m-saida').textContent=r.saida.length;
  $('m-total').textContent='R$ '+Number(r.total_geral).toFixed(2).replace('.',',');
  $('m-pedidos').textContent=r.pedidos;
  const cols=r.saida.length?Object.keys(r.saida[0]):[];
  $('resultado').innerHTML='<table><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr>'+
    r.saida.map(l=>'<tr>'+cols.map(c=>'<td>'+(l[c]??'')+'</td>').join('')+'</tr>').join('')+'</table>';
  $('etapas').innerHTML=r.etapas.map(e=>'<b>'+e.tipo+'</b> '+e.entrada+' → '+e.saida+
    ' <span style="color:#8b949e">('+e.detalhe+')</span>').join('<br>');
}
async function refinar(){
  document.body.classList.add('fluxo');
  try{
    const resp=await fetch('/api/transformar',{method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({csv:$('csv').value,pipeline:JSON.parse($('pipeline').value)})});
    const r=await resp.json();
    if(!resp.ok) throw new Error(r.erro||'erro');
    const total=r.saida.reduce((s,l)=>s+(Number(l.total)||0),0);
    mostrar({entrada:r.entrada,saida:r.saida,etapas:r.etapas,
      total_geral:total,pedidos:r.saida.reduce((s,l)=>s+(Number(l.pedidos)||0),0)});
  }catch(e){ $('resultado').innerHTML='<p style="color:#ff9d8a">Válvula travada: '+e.message+'</p>'; }
  setTimeout(()=>document.body.classList.remove('fluxo'),1300);
}
$('abrir').onclick=refinar; $('girar').onclick=refinar;
carregar();
</script></body></html>
"""
