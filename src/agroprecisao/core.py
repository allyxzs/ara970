"""Núcleo do ARA 970 — Agricultura de Precisão.

Talhão SIMULADO e rotulado: grade de células com umidade e nutriente
fictícios, taxa variável de insumo por célula, irrigação sugerida pelo
déficit de umidade e economia estimada COM incerteza declarada.
Não é recomendação agronômica, não usa sensor real nem rede e não
substitui engenheiro agrônomo nem análise de solo.
"""

from __future__ import annotations

import math

AVISO = (
    "Simulação rotulada: talhão, umidade e nutrientes fictícios, regras "
    "de brinquedo. Não é recomendação agronômica nem substitui análise "
    "de solo e engenheiro agrônomo."
)

PARAMETROS_PADRAO = {
    "meta_umidade_pct": 32.0,
    "meta_nutriente_ppm": 40.0,
    "dose_base_kg_ha": 180.0,
    "preco_insumo_kg": 4.50,
    "incerteza_pct": 15.0,
}


def _numero(valor, campo: str) -> float:
    try:
        v = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"campo '{campo}' precisa ser número") from None
    if not math.isfinite(v):
        raise ValueError(f"campo '{campo}' precisa ser finito")
    return v


def validar(entrada: dict) -> dict:
    """Valida o talhão de entrada e devolve a forma normalizada."""
    if not isinstance(entrada, dict):
        raise ValueError("talhão precisa ser um objeto JSON")
    largura = _numero(entrada.get("largura"), "largura")
    altura = _numero(entrada.get("altura"), "altura")
    celula_ha = _numero(entrada.get("celulaHa"), "celulaHa")
    if largura != int(largura) or not 1 <= largura <= 100:
        raise ValueError("largura precisa ser inteiro entre 1 e 100")
    if altura != int(altura) or not 1 <= altura <= 100:
        raise ValueError("altura precisa ser inteiro entre 1 e 100")
    if celula_ha <= 0:
        raise ValueError("celulaHa precisa ser positivo")
    params = dict(PARAMETROS_PADRAO)
    for chave in params:
        if chave in entrada:
            params[chave] = _numero(entrada[chave], chave)
    if not 0 < params["meta_umidade_pct"] <= 100:
        raise ValueError("meta_umidade_pct precisa estar entre 0 e 100")
    if params["meta_nutriente_ppm"] <= 0 or params["dose_base_kg_ha"] <= 0:
        raise ValueError("meta_nutriente_ppm e dose_base_kg_ha precisam ser positivos")
    if params["preco_insumo_kg"] < 0:
        raise ValueError("preco_insumo_kg não pode ser negativo")
    if not 0 <= params["incerteza_pct"] <= 100:
        raise ValueError("incerteza_pct precisa estar entre 0 e 100")
    celulas_brutas = entrada.get("celulas")
    if not isinstance(celulas_brutas, list) or not celulas_brutas:
        raise ValueError("celulas precisa ser uma lista não vazia")
    vistos = set()
    celulas = []
    for i, bruta in enumerate(celulas_brutas):
        if not isinstance(bruta, dict):
            raise ValueError(f"celulas[{i}] precisa ser objeto")
        linha = _numero(bruta.get("linha"), f"celulas[{i}].linha")
        coluna = _numero(bruta.get("coluna"), f"celulas[{i}].coluna")
        umidade = _numero(bruta.get("umidadePct"), f"celulas[{i}].umidadePct")
        nutriente = _numero(bruta.get("nutrientePpm"), f"celulas[{i}].nutrientePpm")
        if linha != int(linha) or not 0 <= linha < altura:
            raise ValueError(f"celulas[{i}].linha fora do talhão")
        if coluna != int(coluna) or not 0 <= coluna < largura:
            raise ValueError(f"celulas[{i}].coluna fora do talhão")
        if not 0 <= umidade <= 100:
            raise ValueError(f"celulas[{i}].umidadePct precisa estar entre 0 e 100")
        if nutriente < 0:
            raise ValueError(f"celulas[{i}].nutrientePpm não pode ser negativo")
        chave = (int(linha), int(coluna))
        if chave in vistos:
            raise ValueError(f"célula duplicada em linha {chave[0]}, coluna {chave[1]}")
        vistos.add(chave)
        celulas.append({
            "linha": int(linha), "coluna": int(coluna),
            "umidadePct": umidade, "nutrientePpm": nutriente,
        })
    return {
        "largura": int(largura), "altura": int(altura), "celulaHa": celula_ha,
        **params, "celulas": celulas,
    }


def _clamp(v: float, baixo: float, alto: float) -> float:
    return max(baixo, min(alto, v))


def dose_celula(celula: dict, params: dict) -> float:
    """Taxa variável de brinquedo (kg/ha).

    Nutriente baixo pede mais dose (fator 0,45–1,45; na meta, 0,95);
    solo muito seco
    reduz a dose (planta não aproveita) e solo úmido libera um pouco.
    """
    fator_nutriente = _clamp(
        1.45 - 0.5 * celula["nutrientePpm"] / params["meta_nutriente_ppm"], 0.45, 1.45
    )
    desvio_umidade = celula["umidadePct"] - params["meta_umidade_pct"]
    fator_umidade = _clamp(1.0 + desvio_umidade / 200.0, 0.85, 1.08)
    return params["dose_base_kg_ha"] * fator_nutriente * fator_umidade


def irrigacao_mm(celula: dict, params: dict) -> float:
    """Lâmina sugerida pelo déficit de umidade: 0,8 mm por ponto, teto 25."""
    deficit = max(0.0, params["meta_umidade_pct"] - celula["umidadePct"])
    return min(25.0, deficit * 0.8)


def zona(dose: float, dose_base: float) -> str:
    if dose < dose_base * 0.8:
        return "baixa"
    if dose > dose_base * 1.2:
        return "alta"
    return "media"


def planejar(entrada: dict) -> dict:
    t = validar(entrada)
    params = {chave: t[chave] for chave in PARAMETROS_PADRAO}
    celulas = []
    for c in sorted(t["celulas"], key=lambda c: (c["linha"], c["coluna"])):
        dose = dose_celula(c, params)
        celulas.append({
            **c,
            "doseKgHa": round(dose, 2),
            "irrigacaoMm": round(irrigacao_mm(c, params), 2),
            "zona": zona(dose, params["dose_base_kg_ha"]),
        })
    area_total = len(celulas) * t["celulaHa"]
    total_uniforme = params["dose_base_kg_ha"] * area_total
    total_variavel = sum(c["doseKgHa"] for c in celulas) * t["celulaHa"]
    economia_kg = total_uniforme - total_variavel
    economia_rs = economia_kg * params["preco_insumo_kg"]
    margem = abs(economia_rs) * params["incerteza_pct"] / 100.0
    zonas = {}
    for nome in ("baixa", "media", "alta"):
        n = sum(1 for c in celulas if c["zona"] == nome)
        zonas[nome] = {
            "celulas": n,
            "areaHa": round(n * t["celulaHa"], 2),
            "pct": round(n / len(celulas) * 100, 2),
        }
    doses = [c["doseKgHa"] for c in celulas]
    return {
        "aviso": AVISO,
        "largura": t["largura"],
        "altura": t["altura"],
        "celulaHa": t["celulaHa"],
        "parametros": params,
        "totalCelulas": len(celulas),
        "areaTotalHa": round(area_total, 2),
        "umidadeMediaPct": round(sum(c["umidadePct"] for c in celulas) / len(celulas), 2),
        "nutrienteMedioPpm": round(sum(c["nutrientePpm"] for c in celulas) / len(celulas), 2),
        "doseMinKgHa": min(doses),
        "doseMaxKgHa": max(doses),
        "doseMediaKgHa": round(sum(doses) / len(doses), 2),
        "irrigacaoMediaMm": round(sum(c["irrigacaoMm"] for c in celulas) / len(celulas), 2),
        "totalUniformeKg": round(total_uniforme, 2),
        "totalVariavelKg": round(total_variavel, 2),
        "economiaKg": round(economia_kg, 2),
        "economiaPct": round(economia_kg / total_uniforme * 100, 2) if total_uniforme else 0.0,
        "economiaRs": round(economia_rs, 2),
        "economiaRsFaixa": [round(economia_rs - margem, 2), round(economia_rs + margem, 2)],
        "zonas": zonas,
        "celulas": celulas,
    }


def talhao_demo() -> dict:
    """Talhão fictício 8x6 determinístico (fórmula fixa, sem sorteio)."""
    celulas = []
    for linha in range(6):
        for coluna in range(8):
            umidade = 30 + 9 * math.sin(coluna * 0.9 + linha * 0.4) - linha * 1.2
            nutriente = 38 + 16 * math.cos(linha * 0.8 - coluna * 0.5) + (coluna - 3.5) * 2
            celulas.append({
                "linha": linha, "coluna": coluna,
                "umidadePct": round(umidade, 1),
                "nutrientePpm": round(max(4.0, nutriente), 1),
            })
    return {"largura": 8, "altura": 6, "celulaHa": 2.5, **PARAMETROS_PADRAO, "celulas": celulas}


def resultado_demo() -> dict:
    return planejar(talhao_demo())


CORES_ZONA = {"baixa": "#aed581", "media": "#558b2f", "alta": "#6d4c41"}


def grafico_svg(resultado: dict | None = None) -> str:
    """Mapa SVG determinístico do talhão: células por zona de dose."""
    r = resultado or resultado_demo()
    cel = 62
    x0, y0 = 40, 100
    largura = x0 * 2 + r["largura"] * cel + 230
    altura = y0 + r["altura"] * cel + 58
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="#f1e8cf"/>',
        '<text x="40" y="40" font-family="Georgia,serif" font-size="21" fill="#33691e">'
        "ARA 970 · Agricultura de Precisão — talhão simulado</text>",
        f'<text x="40" y="64" font-family="monospace" font-size="12.5" fill="#5d7a3a">'
        f"taxa variável {r['totalVariavelKg']:.0f} kg vs uniforme {r['totalUniformeKg']:.0f} kg · "
        f"economia estimada {r['economiaKg']:.0f} kg ({r['economiaPct']:.1f}%) ±{r['parametros']['incerteza_pct']:.0f}% · "
        "simulação, não é recomendação</text>",
    ]
    for c in r["celulas"]:
        x = x0 + c["coluna"] * cel
        y = y0 + c["linha"] * cel
        partes.append(
            f'<rect x="{x}" y="{y}" width="{cel - 3}" height="{cel - 3}" '
            f'fill="{CORES_ZONA[c["zona"]]}"/>'
        )
        partes.append(
            f'<text x="{x + cel / 2 - 1:.0f}" y="{y + cel / 2 + 4:.0f}" font-family="monospace" '
            f'font-size="12" fill="#fffde7" text-anchor="middle">{c["doseKgHa"]:.0f}</text>'
        )
    lx = x0 + r["largura"] * cel + 28
    for i, (nome, rotulo) in enumerate(
        [("baixa", "dose baixa"), ("media", "dose média"), ("alta", "dose alta")]
    ):
        y = y0 + i * 56
        z = r["zonas"][nome]
        partes.append(f'<rect x="{lx}" y="{y}" width="28" height="28" fill="{CORES_ZONA[nome]}"/>')
        partes.append(
            f'<text x="{lx + 38}" y="{y + 14}" font-family="monospace" font-size="13" fill="#33691e">{rotulo}</text>'
        )
        partes.append(
            f'<text x="{lx + 38}" y="{y + 32}" font-family="monospace" font-size="11.5" '
            f'fill="#5d7a3a">{z["celulas"]} células · {z["areaHa"]:.1f} ha</text>'
        )
    partes.append(
        f'<text x="{lx}" y="{y0 + 3 * 56 + 14}" font-family="monospace" font-size="12" fill="#5d7a3a">'
        f"dose {r['doseMinKgHa']:.0f}–{r['doseMaxKgHa']:.0f} kg/ha</text>"
    )
    partes.append(
        f'<text x="{lx}" y="{y0 + 3 * 56 + 36}" font-family="monospace" font-size="12" fill="#5d7a3a">'
        f"irrigação média {r['irrigacaoMediaMm']:.1f} mm</text>"
    )
    partes.append(
        f'<text x="40" y="{altura - 18}" font-family="monospace" font-size="11.5" fill="#5d7a3a">'
        "número na célula = dose kg/ha · dados fictícios · não substitui análise de solo</text>"
    )
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
