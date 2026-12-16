<p align="center">
  <img src="assets/demo.gif" width="820" alt="Vista aérea do talhão circular: o braço do pivô central gira com torres e jatos sobre as células coloridas por dose">
</p>

<p align="center">
  <img src="assets/logo.svg" width="96" alt="Talhão circular de células verdes e marrons com o braço do pivô central">
</p>

<h1 align="center">ARA 970 — Agricultura de Precisão</h1>

<p align="center"><em>Pesquisa para produzir mais com menos impacto — em simulação rotulada, na sua máquina.</em></p>

<p align="center">
  <img src="assets/print.png" width="820" alt="Talhão circular com pivô central, células por zona de dose e caderno do talhão com a economia estimada">
</p>

A **Agricultura de Precisão** planeja um **talhão simulado**: uma grade
de células com **umidade** e **nutriente** fictícios vira **taxa
variável** de insumo célula a célula (quem está pobre recebe mais, quem
está rico recebe menos), **irrigação sugerida** pelo déficit de umidade
e uma **economia estimada com incerteza declarada** contra a dose
uniforme. Tudo **100% na sua máquina**, em Python só com a biblioteca
padrão.

> **Honestidade científica:** é uma **simulação rotulada** com regras de
> brinquedo. Não há sensor real, rede nem IA, e a economia vem sempre
> com **faixa de incerteza** — inclusive pode ser **negativa** num
> talhão pobre, e o agente diz isso. Não é recomendação agronômica nem
> substitui análise de solo e engenheiro agrônomo.

É o agente **970** da família ARA (9xx — Inteligência & Pesquisa).

## A demonstração

`./bin/ara970 demo` planeja um talhão fictício de 8×6 células
(2,5 ha cada, 120 ha), sempre com os mesmos valores:

| Grandeza | Valor |
|---|---|
| umidade média | 27,76% (meta 32%) |
| nutriente médio | 40,04 ppm (meta 40 ppm) |
| dose variável | 125,93–229,75 kg/ha (média 167,22) |
| irrigação média | 4,15 mm |
| total uniforme | 21.600,00 kg |
| total em taxa variável | 20.066,58 kg |
| **economia estimada** | **1.533,42 kg (7,10%)** |
| economia em dinheiro | R$ 6.900,41 — faixa R$ 5.865,35 a R$ 7.935,47 (±15%) |

Zonas de manejo: **10 células** de dose baixa (25 ha), **35** de dose
média (87,5 ha) e **3** de dose alta (7,5 ha).

<p align="center">
  <img src="assets/grafico.svg" width="820" alt="Mapa SVG do talhão com células coloridas por zona e a dose de cada célula">
</p>

## Como o planejamento funciona

1. **Fator nutriente**: `1,45 − 0,5 × nutriente/meta` (limitado a
   0,45–1,45; na meta vale 0,95) — solo pobre pede mais dose.
2. **Fator umidade**: solo muito seco reduz a dose (a planta não
   aproveita), solo úmido libera um pouco (0,85–1,08).
3. **Dose da célula** = dose base × fator nutriente × fator umidade.
4. **Irrigação** = 0,8 mm por ponto de déficit de umidade, teto 25 mm.
5. **Economia** = uniforme − variável, em kg, % e R$, sempre com a
   faixa de incerteza declarada.

## Como rodar

Pré-requisito: Python 3.10+ (zero dependências).

```sh
./bin/ara970 demo                        # talhão fictício da demo
./bin/ara970 planejar exemplo/talhao.json  # planeja o seu talhão (JSON)
./bin/ara970 grafico assets/grafico.svg  # mapa SVG da demo
./bin/ara970 serve                       # talhão web em http://127.0.0.1:9700
./bin/ara970 --help                      # ajuda completa
```

Formato do talhão (veja `exemplo/talhao.json`):

```json
{"largura":4,"altura":3,"celulaHa":2.5,"dose_base_kg_ha":180,
 "celulas":[{"linha":0,"coluna":0,"umidadePct":24,"nutrientePpm":18}]}
```

Parâmetros opcionais: `meta_umidade_pct`, `meta_nutriente_ppm`,
`dose_base_kg_ha`, `preco_insumo_kg`, `incerteza_pct`. Também dá para
usar o `Makefile`: `make demo`, `make serve`, `make test`, `make check`.

## O talhão web

`./bin/ara970 serve` abre o talhão em **http://127.0.0.1:9700** — só
nesta máquina, nunca na rede. A interface é a **vista aérea do talhão
com pivô central**: campo circular com anéis, **braço do pivô girando**
com torres e jatos, células coloridas por zona de dose e o **caderno do
talhão** ao lado. Ajuste dose base e preço do insumo e replaneje a
safra; clique numa célula para ler umidade, nutriente, dose e
irrigação. Tudo desenhado à mão em CSS, fontes do sistema, zero CDN —
funciona offline.

### API JSON

| Rota | Método | O que faz |
|---|---|---|
| `/` | GET | o talhão (HTML) |
| `/api/health` | GET | `{"ok":true, ...}` |
| `/api/demo` | GET | talhão da demo + resultado |
| `/api/planejar` | POST | `{"talhao":{...}}` → doses, zonas, economia com faixa |

Respostas: `200` sucesso, `400` talhão inválido, `404` rota
desconhecida. Corpo limitado a 256 KB, `Cache-Control: no-store`.

```sh
curl -s http://127.0.0.1:9700/api/health
```

## Testes

```sh
make test    # python3 -m unittest discover -s tests -v
make check   # testes + grafico byte a byte + demo + planejar no exemplo
```

Os testes cobrem valores fixos da demo, determinismo, dose na meta e
nos extremos, irrigação com teto, zonas, economia negativa declarada,
validação do talhão, gráfico determinístico e o servidor (health,
página, demo e planejar).

## Privacidade

Local e privado por construção: o servidor escuta só em `127.0.0.1`,
não há chamadas de rede, CDN, fonte externa, conta ou telemetria. Seus
talhões não saem da máquina.

## Licença

MIT — veja [LICENSE](LICENSE). Copyright (c) 2026 allyxzs.
