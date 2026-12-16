"""Vista aérea do talhão com pivô central girando (HTML inline, sem CDN)."""

PAGINA_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 970 — Talhão com Pivô Central · Agricultura de Precisão</title>
<style>
  *{box-sizing:border-box}
  body{margin:0;background:#e9dfc3;color:#2e3d1a;font-family:Georgia,'Times New Roman',serif;
    background-image:repeating-linear-gradient(90deg,rgba(93,122,58,.10) 0 26px,transparent 26px 52px)}
  .fazenda{max-width:1040px;margin:24px auto;padding:24px 28px 30px;background:#f7f0d8;
    border:2px solid #8a9a5b;box-shadow:0 16px 44px rgba(62,74,32,.35)}
  h1{margin:0;font-size:29px;color:#33691e;letter-spacing:.5px}
  .sub{font-style:italic;color:#5d7a3a;margin-top:4px}
  .aviso{font-family:ui-monospace,Menlo,monospace;font-size:12.5px;border:1px dashed #b8860b;
    background:#fff8e1;padding:9px 13px;margin:16px 0;color:#5d4037}
  .palco{display:grid;grid-template-columns:520px 1fr;gap:26px;align-items:start}
  @media(max-width:860px){.palco{grid-template-columns:1fr}}
  .talhao{position:relative;width:520px;height:520px;max-width:100%;aspect-ratio:1;
    border-radius:50%;overflow:hidden;border:6px solid #6d8f3f;
    box-shadow:inset 0 0 0 4px #f7f0d8,0 10px 28px rgba(62,74,32,.4);margin:0 auto}
  .grade{position:absolute;inset:0;display:grid;gap:2px;background:#d7e8b0}
  .cel{display:flex;align-items:center;justify-content:center;font-family:ui-monospace,monospace;
    font-size:12px;color:#fffde7;cursor:pointer}
  .cel:hover{outline:2px solid #fff;outline-offset:-2px}
  .aneis{position:absolute;inset:0;border-radius:50%;pointer-events:none;
    background:repeating-radial-gradient(circle at center,transparent 0 63px,rgba(255,253,231,.45) 63px 65px)}
  .pivo{position:absolute;left:50%;top:50%;width:50%;height:10px;margin-top:-5px;z-index:3;
    transform-origin:0 50%;animation:gira 26s linear infinite;pointer-events:none}
  .pivo .braco{position:absolute;inset:0;background:repeating-linear-gradient(90deg,#78909c 0 34px,#546e7a 34px 40px);
    border-radius:5px;box-shadow:0 3px 8px rgba(0,0,0,.35)}
  .pivo .torre{position:absolute;top:50%;width:16px;height:16px;margin:-8px 0 0 -8px;border-radius:50%;
    background:#37474f;border:3px solid #b0bec5}
  .pivo .jato{position:absolute;top:14px;width:26px;height:34px;margin-left:-13px;
    background:linear-gradient(180deg,rgba(79,195,247,.75),transparent);
    clip-path:polygon(42% 0,58% 0,100% 100%,0 100%)}
  @keyframes gira{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
  .centro{position:absolute;left:50%;top:50%;width:34px;height:34px;margin:-17px;z-index:4;
    border-radius:50%;background:#37474f;border:4px solid #b0bec5}
  .painel{font-family:ui-monospace,Menlo,monospace;font-size:13.5px;line-height:1.9}
  .painel h2{font-family:Georgia,serif;color:#33691e;margin:0 0 8px;font-size:19px}
  .painel b{color:#1b5e20}
  .legenda i{display:inline-block;width:14px;height:14px;margin-right:8px;vertical-align:-2px}
  .controles{margin-top:18px;display:flex;gap:20px;flex-wrap:wrap;align-items:end;
    font-family:ui-monospace,monospace;font-size:12px}
  .controles label{display:block;color:#5d7a3a;letter-spacing:1px}
  input[type=range]{accent-color:#558b2f;width:180px}
  button{background:#33691e;color:#f1f8e9;border:2px solid #1b5e20;padding:9px 18px;
    font-family:inherit;letter-spacing:1.5px;cursor:pointer}
  button:hover{background:#558b2f}
  #leitura{margin-top:14px;font-family:ui-monospace,monospace;font-size:13px;color:#6d4c41;min-height:20px}
  footer{margin-top:18px;text-align:center;font-style:italic;color:#5d7a3a;font-size:13px}
</style>
</head>
<body>
<div class="fazenda">
  <h1>ARA 970 · Talhão com Pivô Central</h1>
  <div class="sub">Agricultura de Precisão — pesquisa para produzir mais com menos impacto (simulado)</div>
  <div class="aviso">⚠ SIMULAÇÃO ROTULADA: talhão, umidade e nutrientes fictícios, regras de
  brinquedo calculadas nesta máquina (127.0.0.1:9700), sem sensor real e sem rede. Não é
  recomendação agronômica nem substitui análise de solo e engenheiro agrônomo. A economia é
  estimada <b>com incerteza declarada</b>.</div>
  <div class="palco">
    <div class="talhao" id="talhao">
      <div class="grade" id="grade"></div>
      <div class="aneis"></div>
      <div class="pivo" id="pivo"><div class="braco"></div></div>
      <div class="centro"></div>
    </div>
    <aside class="painel">
      <h2>Caderno do talhão</h2>
      <div id="numeros">carregando o talhão…</div>
      <div class="legenda" id="legenda"></div>
    </aside>
  </div>
  <div class="controles">
    <div><label for="dose">DOSE BASE (kg/ha): <b id="doseVal">180</b></label>
      <input type="range" id="dose" min="80" max="320" step="10" value="180"></div>
    <div><label for="preco">PREÇO DO INSUMO (R$/kg): <b id="precoVal">4,50</b></label>
      <input type="range" id="preco" min="1" max="10" step="0.5" value="4.5"></div>
    <button id="replanejar">REPLANEJAR SAFRA</button>
  </div>
  <div id="leitura">Clique numa célula do talhão para ler umidade, nutriente, dose e irrigação.</div>
  <footer>número na célula = dose em kg/ha · o braço do pivô gira sobre as zonas de manejo</footer>
</div>
<script>
const CORES={baixa:'#aed581',media:'#558b2f',alta:'#6d4c41'};
const ROTULOS={baixa:'dose baixa',media:'dose média',alta:'dose alta'};
let talhaoDemo=null;
// torres e jatos do pivô
const pivo=document.getElementById('pivo');
[18,42,66,90].forEach(p=>{
  const t=document.createElement('div');t.className='torre';t.style.left=p+'%';pivo.appendChild(t);
  const j=document.createElement('div');j.className='jato';j.style.left=p+'%';pivo.appendChild(j);
});
function brl(v){return v.toLocaleString('pt-BR',{style:'currency',currency:'BRL'});}
function desenhar(r){
  const grade=document.getElementById('grade');
  grade.style.gridTemplateColumns='repeat('+r.largura+',1fr)';
  grade.innerHTML='';
  for(const c of r.celulas){
    const d=document.createElement('div');
    d.className='cel';d.style.background=CORES[c.zona];
    d.textContent=Math.round(c.doseKgHa);
    d.title='linha '+c.linha+', coluna '+c.coluna;
    d.onclick=()=>{
      document.getElementById('leitura').textContent=
        'célula linha '+c.linha+', coluna '+c.coluna+' · umidade '+c.umidadePct+'% · nutriente '+
        c.nutrientePpm+' ppm · dose '+c.doseKgHa+' kg/ha ('+ROTULOS[c.zona]+') · irrigação '+
        c.irrigacaoMm+' mm';
    };
    grade.appendChild(d);
  }
  document.getElementById('numeros').innerHTML=
    'área <b>'+r.areaTotalHa+' ha</b> · '+r.totalCelulas+' células<br>'+
    'umidade média <b>'+r.umidadeMediaPct+'%</b> · nutriente médio <b>'+r.nutrienteMedioPpm+' ppm</b><br>'+
    'dose <b>'+r.doseMinKgHa+'–'+r.doseMaxKgHa+' kg/ha</b> (média '+r.doseMediaKgHa+')<br>'+
    'irrigação média <b>'+r.irrigacaoMediaMm+' mm</b><br>'+
    'uniforme <b>'+r.totalUniformeKg+' kg</b> → taxa variável <b>'+r.totalVariavelKg+' kg</b><br>'+
    'economia estimada <b>'+r.economiaKg+' kg ('+r.economiaPct+'%)</b><br>'+
    'em dinheiro <b>'+brl(r.economiaRs)+'</b>, faixa com incerteza '+
    '<b>'+brl(r.economiaRsFaixa[0])+' a '+brl(r.economiaRsFaixa[1])+'</b>';
  document.getElementById('legenda').innerHTML=Object.keys(CORES).map(z=>
    '<div><i style="background:'+CORES[z]+'"></i>'+ROTULOS[z]+' — '+r.zonas[z].celulas+
    ' células · '+r.zonas[z].areaHa+' ha</div>').join('');
}
async function carregar(){
  const r=await (await fetch('/api/demo')).json();
  desenhar(r.resultado);
  talhaoDemo=r.talhao;
}
async function replanejar(){
  if(!talhaoDemo) return;
  const talhao=Object.assign({},talhaoDemo,{
    dose_base_kg_ha:Number(document.getElementById('dose').value),
    preco_insumo_kg:Number(document.getElementById('preco').value)});
  const resp=await fetch('/api/planejar',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({talhao})});
  const dados=await resp.json();
  if(resp.ok) desenhar(dados);
  else document.getElementById('leitura').textContent='erro: '+(dados.erro||resp.status);
}
document.getElementById('dose').oninput=e=>{document.getElementById('doseVal').textContent=e.target.value;};
document.getElementById('preco').oninput=e=>{
  document.getElementById('precoVal').textContent=Number(e.target.value).toFixed(2).replace('.',',');};
document.getElementById('replanejar').onclick=replanejar;
carregar();
</script>
</body>
</html>
"""
