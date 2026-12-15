#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) — a refinaria do ARA 610."""
import math
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTE_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def f(caminho, tamanho):
    return ImageFont.truetype(caminho, tamanho)


def tanque(d, x, y, w, h, rotulo, linhas, nivel):
    d.rounded_rectangle([x, y, x + w, y + h], 34, fill=(57, 66, 77), outline=(16, 19, 26), width=4)
    d.rounded_rectangle([x + 8, y + h - nivel, x + w - 8, y + h - 8], 26, fill=(242, 181, 68))
    for i in range(6):
        rx = x + 22 + i * (w - 44) // 5
        d.ellipse([rx - 4, y + 12, rx + 4, y + 20], fill=(16, 19, 26))
        d.ellipse([rx - 4, y + h - 20, rx + 4, y + h - 12], fill=(16, 19, 26))
    d.text((x + w // 2, y + 34), rotulo, font=f(FONTE, 17), fill=(255, 217, 122), anchor="mm")
    for i, linha in enumerate(linhas):
        d.text((x + 22, y + 62 + i * 26), linha, font=f(MONO, 15), fill=(20, 24, 32))


def cena(quadro=0):
    img = Image.new("RGB", (820, 460), (29, 33, 38))
    d = ImageDraw.Draw(img)
    for y in range(0, 460, 48):
        d.line([0, y, 820, y], fill=(22, 26, 31), width=2)
    for x in range(0, 820, 94):
        d.line([x, 0, x, 460], fill=(22, 26, 31), width=2)
    d.rounded_rectangle([36, 26, 560, 86], 6, fill=(242, 181, 68), outline=(110, 77, 13), width=4)
    d.text((56, 56), "ARA 610 · REFINARIA DE DADOS", font=f(FONTE, 27), fill=(36, 26, 5), anchor="lm")
    d.text((38, 108), "ETL local: 11 linhas brutas → R$ 7.011,00 refinados",
           font=f(FONTE_R, 18), fill=(201, 209, 217))
    tanque(d, 40, 150, 250, 250, "TANQUE BRUTO",
           ["id,regiao,valor", "1,Sul,1.250,00", "2,Sudeste,890,50",
            "3,Sul,430,00 …", "11 linhas"], 120)
    tanque(d, 530, 150, 250, 250, "TANQUE REFINADO",
           ["Sul      2010,00", "Sudeste  2001,00", "Norte    2000,00",
            "Nordeste 1000,00", "8 pedidos"], 170)
    # tubulações com fluxo animado
    for y in (205, 285, 365):
        d.rectangle([290, y - 13, 530, y + 13], fill=(91, 102, 114), outline=(16, 19, 26), width=3)
        for i in range(5):
            fx = 300 + ((i * 52 + quadro * 18) % 220)
            d.ellipse([fx, y - 6, fx + 12, y + 6], fill=(242, 181, 68))
    # válvula (roda vermelha girando)
    cx, cy, r = 410, 285, 46
    ang = quadro * 30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(176, 58, 46), width=11)
    for k in range(3):
        a = math.radians(ang + k * 60)
        d.line([cx - r * math.cos(a), cy - r * math.sin(a),
                cx + r * math.cos(a), cy + r * math.sin(a)], fill=(176, 58, 46), width=8)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(110, 30, 20))
    # manômetro
    d.ellipse([612, 22, 700, 110], fill=(253, 246, 227), outline=(69, 78, 89), width=8)
    a = math.radians(-120 + quadro * 12)
    d.line([656, 66, 656 + 30 * math.cos(a), 66 + 30 * math.sin(a)], fill=(176, 58, 46), width=4)
    d.text((656, 92), "pressão", font=f(FONTE_R, 12), fill=(36, 26, 5), anchor="mm")
    d.text((38, 430), "filtrar → converter → deduplicar → mascarar → agregar · 127.0.0.1:6100",
           font=f(MONO, 15), fill=(139, 148, 158))
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena(4).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(i) for i in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=140, loop=0)
    print("assets gerados: print.png, demo.gif (12 quadros)")


if __name__ == "__main__":
    main()
