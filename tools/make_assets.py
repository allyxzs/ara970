#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460): vista aérea do
talhão circular com o pivô central girando. Células e doses vêm do
mapa REAL de assets/grafico.svg; números, da saída de `./bin/ara970 demo`."""
import math
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
L, A = 820, 460
FD = "/usr/share/fonts/truetype/dejavu/"


def fonte(nome, tam):
    return ImageFont.truetype(FD + nome, tam)


SERIF_B = lambda t: fonte("DejaVuSerif-Bold.ttf", t)  # noqa: E731
SERIF_I = lambda t: fonte("DejaVuSerif.ttf", t)  # noqa: E731
MONO = lambda t: fonte("DejaVuSansMono.ttf", t)  # noqa: E731

CORES = {"#aed581": (174, 213, 129), "#558b2f": (85, 139, 47), "#6d4c41": (109, 76, 65)}


def ler_dados():
    saida = subprocess.run([str(RAIZ / "bin" / "ara970"), "demo"],
                           capture_output=True, text=True, check=True, cwd=RAIZ).stdout
    economia = re.search(r"economia_kg: ([\d.]+)", saida)
    pct = re.search(r"economia_pct: ([\d.]+)", saida)
    svg = (RAIZ / "assets" / "grafico.svg").read_text(encoding="utf-8")
    celulas = re.findall(
        r'<rect x="\d+" y="\d+" width="59" height="59" fill="(#[0-9a-f]+)"/>\s*'
        r'<text[^>]*>(\d+)</text>', svg)
    if len(celulas) != 48 or not (economia and pct):
        sys.exit(f"demo/grafico inesperados: {len(celulas)} células")
    return celulas, economia.group(1), pct.group(1)


def cena(celulas, economia, pct, angulo=-32):
    img = Image.new("RGB", (L, A), (233, 223, 195))
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, L, 52):  # sulcos do fundo
        d.rectangle([x, 0, x + 26, A], fill=(93, 122, 58, 26))
    d.text((30, 20), "ARA 970 · Talhão com Pivô Central", font=SERIF_B(25), fill=(51, 105, 30))
    d.text((30, 54), "Agricultura de Precisão — simulação rotulada, não é recomendação agronômica",
           font=SERIF_I(13.5), fill=(93, 122, 58))
    # talhão circular 8x6 recortado em círculo
    cx, cy, raio = 230, 262, 168
    mascara = Image.new("L", (L, A), 0)
    ImageDraw.Draw(mascara).ellipse([cx - raio, cy - raio, cx + raio, cy + raio], fill=255)
    campo = Image.new("RGB", (L, A), (215, 232, 176))
    dc = ImageDraw.Draw(campo)
    larg_cel = 2 * raio / 8
    alt_cel = 2 * raio / 6
    for i, (cor, dose) in enumerate(celulas):
        linha, coluna = divmod(i, 8)
        x = cx - raio + coluna * larg_cel
        y = cy - raio + linha * alt_cel
        dc.rectangle([x, y, x + larg_cel - 2, y + alt_cel - 2], fill=CORES[cor])
        dc.text((x + larg_cel / 2, y + alt_cel / 2), dose, font=MONO(12),
                fill=(255, 253, 231), anchor="mm")
    img.paste(campo, (0, 0), mascara)
    d = ImageDraw.Draw(img, "RGBA")
    for r in (56, 112, 168):  # anéis do pivô
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 253, 231, 140), width=2)
    d.ellipse([cx - raio, cy - raio, cx + raio, cy + raio], outline=(109, 143, 63), width=6)
    # braço do pivô com torres e jatos
    rad = math.radians(angulo)
    ponta = (cx + raio * math.cos(rad), cy + raio * math.sin(rad))
    d.line([(cx, cy), ponta], fill=(84, 110, 122), width=11)
    d.line([(cx, cy), ponta], fill=(120, 144, 156), width=5)
    for frac in (0.35, 0.62, 0.9):
        tx, ty = cx + raio * frac * math.cos(rad), cy + raio * frac * math.sin(rad)
        d.polygon([(tx - 13, ty + 6), (tx + 13, ty + 6), (tx, ty + 44)],
                  fill=(79, 195, 247, 110))
        d.ellipse([tx - 9, ty - 9, tx + 9, ty + 9], fill=(55, 71, 79),
                  outline=(176, 190, 197), width=3)
    d.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=(55, 71, 79),
              outline=(176, 190, 197), width=4)
    # caderno lateral
    px = 448
    d.rectangle([px, 96, L - 30, 400], fill=(247, 240, 216), outline=(138, 154, 91), width=2)
    d.text((px + 18, 112), "Caderno do talhão", font=SERIF_B(19), fill=(51, 105, 30))
    linhas = [
        "área 120 ha · 48 células",
        "dose média 167 kg/ha",
        "uniforme 21600 kg",
        "taxa variável 20067 kg",
        f"economia {economia} kg ({pct}%)",
        "incerteza ±15% declarada",
    ]
    for i, texto in enumerate(linhas):
        cor = (27, 94, 32) if texto.startswith("economia") else (46, 61, 26)
        d.text((px + 18, 150 + i * 32), texto, font=MONO(15), fill=cor)
    legenda = [("#aed581", "dose baixa"), ("#558b2f", "dose média"), ("#6d4c41", "dose alta")]
    for i, (cor, rotulo) in enumerate(legenda):
        x = px + 18 + i * 118
        d.rectangle([x, 356, x + 18, 374], fill=CORES[cor])
        d.text((x + 24, 356), rotulo, font=MONO(11.5), fill=(46, 61, 26))
    d.text((30, A - 28), "127.0.0.1:9700 · número na célula = dose kg/ha · dados fictícios",
           font=MONO(12.5), fill=(93, 122, 58))
    return img


def main():
    celulas, economia, pct = ler_dados()
    cena(celulas, economia, pct).save(RAIZ / "assets" / "print.png")
    quadros = [cena(celulas, economia, pct, angulo=-32 + i * 15) for i in range(12)]
    quadros[0].save(RAIZ / "assets" / "demo.gif", save_all=True,
                    append_images=quadros[1:], duration=420, loop=0)
    print("assets gerados: print.png e demo.gif (12 quadros)")


if __name__ == "__main__":
    main()
