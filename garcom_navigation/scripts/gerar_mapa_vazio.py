#!/usr/bin/env python3
"""Gera o mapa "laboratorio": um retangulo livre que funciona como cerca virtual.

O robo nunca planeja rota para fora do retangulo. O que existe de verdade dentro
dele (mesas, cadeiras, pessoas, paredes) o laser enxerga na hora e o robo desvia.

Uso (metros, medidos a partir de onde o robo estava quando o RosAria ligou;
x = para a frente do robo, y = para a esquerda):
  rosrun garcom_navigation gerar_mapa_vazio.py                 (padrao: -1 5 -2 2)
  rosrun garcom_navigation gerar_mapa_vazio.py x_min x_max y_min y_max

Escreve garcom_navigation/maps/laboratorio.pgm e laboratorio.yaml.
"""
import math
import os
import sys

RES = 0.05
MARGEM = 0.5  # faixa desconhecida em volta da cerca
LIVRE, DESCONHECIDO = 254, 205


def main():
    args = sys.argv[1:]
    if args and len(args) != 4:
        print(__doc__)
        sys.exit(1)
    x_min, x_max, y_min, y_max = (float(a) for a in args) if args else (-1.0, 5.0, -2.0, 2.0)
    if x_min >= 0 or x_max <= 0 or y_min >= 0 or y_max <= 0:
        print("A base (0, 0) precisa ficar dentro da cerca: x_min < 0 < x_max e y_min < 0 < y_max.")
        sys.exit(1)
    x0, y0 = x_min - MARGEM, y_min - MARGEM
    largura = int(math.ceil((x_max + MARGEM - x0) / RES))
    altura = int(math.ceil((y_max + MARGEM - y0) / RES))
    linhas = []
    for j in range(altura - 1, -1, -1):  # primeira linha da imagem = topo do mapa
        y = y0 + (j + 0.5) * RES
        linha = bytearray(largura)
        for i in range(largura):
            x = x0 + (i + 0.5) * RES
            linha[i] = LIVRE if (x_min <= x <= x_max and y_min <= y <= y_max) else DESCONHECIDO
        linhas.append(bytes(linha))

    pasta = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "maps")
    os.makedirs(pasta, exist_ok=True)
    with open(os.path.join(pasta, "laboratorio.pgm"), "wb") as f:
        f.write(b"P5\n# Robo Garcom: cerca virtual do laboratorio\n%d %d\n255\n" % (largura, altura))
        f.write(b"".join(linhas))
    with open(os.path.join(pasta, "laboratorio.yaml"), "w") as f:
        f.write("# Gerado por garcom_navigation/scripts/gerar_mapa_vazio.py\n")
        f.write("# Cerca virtual: x de %.2f a %.2f m, y de %.2f a %.2f m\n" % (x_min, x_max, y_min, y_max))
        f.write("image: laboratorio.pgm\nresolution: %.3f\norigin: [%.3f, %.3f, 0.0]\n" % (RES, x0, y0))
        f.write("negate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.196\n")
    print("Mapa do laboratorio: cerca de x %.1f a %.1f m, y %.1f a %.1f m (%s)" % (x_min, x_max, y_min, y_max, pasta))


if __name__ == "__main__":
    main()
