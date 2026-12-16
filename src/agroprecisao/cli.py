"""CLI do ARA 970: demo, planejar, grafico, serve."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import grafico_svg, planejar, resultado_demo
from .server import PORTA_PADRAO, servir


def imprimir_resultado(r: dict) -> None:
    p = r["parametros"]
    print("ARA 970 — Agricultura de Precisão (talhão com pivô central)")
    print(r["aviso"])
    print(f"talhao: {r['largura']}x{r['altura']} ({r['totalCelulas']} células de "
          f"{r['celulaHa']} ha = {r['areaTotalHa']} ha)")
    print(f"parametros: meta_umidade={p['meta_umidade_pct']}% "
          f"meta_nutriente={p['meta_nutriente_ppm']}ppm dose_base={p['dose_base_kg_ha']}kg/ha "
          f"preco=R${p['preco_insumo_kg']:.2f}/kg incerteza=±{p['incerteza_pct']:.0f}%")
    print(f"umidade_media_pct: {r['umidadeMediaPct']}")
    print(f"nutriente_medio_ppm: {r['nutrienteMedioPpm']}")
    print(f"dose_min_kg_ha: {r['doseMinKgHa']}")
    print(f"dose_max_kg_ha: {r['doseMaxKgHa']}")
    print(f"dose_media_kg_ha: {r['doseMediaKgHa']}")
    print(f"irrigacao_media_mm: {r['irrigacaoMediaMm']}")
    for nome in ("baixa", "media", "alta"):
        z = r["zonas"][nome]
        print(f"zona_{nome}: {z['celulas']} células · {z['areaHa']} ha · {z['pct']}%")
    print(f"total_uniforme_kg: {r['totalUniformeKg']}")
    print(f"total_variavel_kg: {r['totalVariavelKg']}")
    print(f"economia_kg: {r['economiaKg']}")
    print(f"economia_pct: {r['economiaPct']}")
    print(f"economia_rs: {r['economiaRs']}")
    print(f"economia_rs_faixa: {r['economiaRsFaixa'][0]} a {r['economiaRsFaixa'][1]} "
          f"(incerteza ±{p['incerteza_pct']:.0f}%)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ara970",
        description=(
            "ARA 970 — Agricultura de Precisão (talhão com pivô central). "
            "Taxa variável e irrigação sobre talhão simulado e rotulado: "
            "não é recomendação agronômica, sem rede."
        ),
    )
    parser.add_argument("--version", action="version", version=f"ara970 {__version__}")
    sub = parser.add_subparsers(dest="comando")
    sub.add_parser("demo", help="talhão fictício da demo (8x6, determinístico)")
    p_plan = sub.add_parser("planejar", help="planeja a partir de um talhão JSON")
    p_plan.add_argument("arquivo", help="JSON do talhão (veja exemplo/talhao.json)")
    p_graf = sub.add_parser("grafico", help="mapa SVG do talhão da demo")
    p_graf.add_argument("arquivo", nargs="?", help="arquivo de saída (padrão: stdout)")
    p_serve = sub.add_parser("serve", help=f"talhão web em 127.0.0.1:{PORTA_PADRAO}")
    p_serve.add_argument("--porta", type=int, default=PORTA_PADRAO)

    args = parser.parse_args(argv)
    try:
        if args.comando is None:
            parser.print_help()
            return 0
        if args.comando == "demo":
            imprimir_resultado(resultado_demo())
        elif args.comando == "planejar":
            with open(args.arquivo, encoding="utf-8") as f:
                talhao = json.load(f)
            imprimir_resultado(planejar(talhao))
        elif args.comando == "grafico":
            svg = grafico_svg()
            if args.arquivo:
                with open(args.arquivo, "w", encoding="utf-8") as f:
                    f.write(svg)
            else:
                sys.stdout.write(svg)
        elif args.comando == "serve":
            servir(args.porta)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
