#!/usr/bin/env python3
"""Gera o mapa e os pontos do CORREDOR do laboratorio (demonstracao no P3-DX real).

Tudo sai das medidas abaixo, feitas com trena e celular no corredor:
  - garcom_navigation/maps/corredor.pgm e corredor.yaml   (mapa da navegacao)
  - garcom_navigation/config/pontos_corredor.yaml          (base, bancada e mesas)
  - garcom_simulation/config/corredor_mundo.yaml           (paredes para o simulador 2D)

Mudou alguma medida? Edite aqui e rode de novo:
  rosrun garcom_simulation gerar_corredor.py

Como o robo nao tem localizacao (AMCL), o mapa e desenhado a partir da BASE:
(0, 0) e a marca da base no chao e o eixo x aponta para onde o robo fica virado
quando o RosAria liga (de costas para o laboratorio, olhando o corredor).
Por isso o robo SEMPRE precisa estar na marca da base, virado para o corredor,
quando o RosAria for ligado.

Junto das paredes fica uma faixa "desconhecida" (cinza no RViz). O robo nao entra
nela e, se a odometria escorregar alguns centimetros, a parede de verdade continua
caindo dentro da faixa, entao o laser nao confunde a parede com uma pessoa.
"""
import math
import os

# ------------------------------------------------------------------ medidas (m)
LARGURA = 3.30          # da parede das portas ate o cobogo
COMPRIMENTO = 15.5      # trecho do corredor que entra no mapa, a partir da parede do laboratorio
BASE_U = 2.5            # base: distancia ate a parede do laboratorio
BASE_V = LARGURA / 2    # base: no meio da largura do corredor
PORTA_LAB = 0.90        # largura da porta do laboratorio
PORTA_LAB_CENTRO = 2.25  # da parede das portas ate o meio da porta do lab (ela fica no canto do cobogo)

# portas da parede das portas, a partir da parede do laboratorio:
# (ponto, nome, onde a porta comeca, largura da porta)
NUPESP_INICIO = 0.20                       # a porta do Nupesp fica quase no canto
BRANCA_INICIO = NUPESP_INICIO + 0.90 + 8.60  # 8,60 m entre a porta do Nupesp e a branca
MADEIRA_INICIO = BRANCA_INICIO + 0.70 + 2.90  # 2,90 m entre a branca e a de madeira
PORTAS = [
    ("mesa_1", "do Nupesp", NUPESP_INICIO, 0.90),
    ("mesa_2", "branca", BRANCA_INICIO, 0.70),
    ("mesa_3", "de madeira", MADEIRA_INICIO, 0.70),
]

DIST_PORTA = 1.0        # o centro do robo para a 1 m da parede, de frente para a porta
DIST_BANCADA = 1.0      # e a 1 m da porta do laboratorio (bancada de retirada)
FAIXA = 0.25            # faixa desconhecida junto das paredes
PAREDE = 0.15           # espessura das paredes
RES = 0.05

LIVRE, OCUPADO, DESCONHECIDO = 254, 0, 205

PASTA = os.path.dirname(os.path.realpath(__file__))
NAV = os.path.join(PASTA, "..", "..", "garcom_navigation")
SIM = os.path.join(PASTA, "..")


def para_mapa(u, v):
    """Corredor (u: da parede do lab para o fundo; v: da parede das portas para o cobogo)
    para o mapa (x: frente do robo na base; y: esquerda do robo, lado do cobogo)."""
    return u - BASE_U, v - BASE_V


def tipo_celula(u, v):
    portas = [(ini, ini + larg) for _, _, ini, larg in PORTAS]
    lab = (PORTA_LAB_CENTRO - PORTA_LAB / 2, PORTA_LAB_CENTRO + PORTA_LAB / 2)
    # paredes (as portas aparecem como vaos cinza)
    if -PAREDE <= v < 0 and -PAREDE <= u <= COMPRIMENTO:
        return DESCONHECIDO if any(a <= u <= b for a, b in portas) else OCUPADO
    if LARGURA <= v < LARGURA + PAREDE and -PAREDE <= u <= COMPRIMENTO:
        return OCUPADO
    if -PAREDE <= u < 0 and -PAREDE <= v < LARGURA + PAREDE:
        return DESCONHECIDO if lab[0] <= v <= lab[1] else OCUPADO
    if FAIXA <= u <= COMPRIMENTO and FAIXA <= v <= LARGURA - FAIXA:
        return LIVRE
    return DESCONHECIDO


def gerar_mapa():
    u0, u1 = -0.6, COMPRIMENTO + 0.5
    v0, v1 = -0.6, LARGURA + 0.6
    largura = int(round((u1 - u0) / RES))
    altura = int(round((v1 - v0) / RES))
    linhas = []
    for j in range(altura - 1, -1, -1):  # primeira linha da imagem = topo do mapa (y maior)
        v = v0 + (j + 0.5) * RES
        linhas.append(bytes(tipo_celula(u0 + (i + 0.5) * RES, v) for i in range(largura)))
    with open(os.path.join(NAV, "maps", "corredor.pgm"), "wb") as f:
        f.write(b"P5\n# Robo Garcom: corredor do laboratorio\n%d %d\n255\n" % (largura, altura))
        f.write(b"".join(linhas))
    x0, y0 = para_mapa(u0, v0)
    with open(os.path.join(NAV, "maps", "corredor.yaml"), "w") as f:
        f.write("# Gerado por garcom_simulation/scripts/gerar_corredor.py (nao edite a mao)\n")
        f.write("# (0, 0) = marca da base; x = para o fundo do corredor; y = para o lado do cobogo\n")
        f.write("image: corredor.pgm\nresolution: %.3f\norigin: [%.3f, %.3f, 0.0]\n" % (RES, x0, y0))
        f.write("negate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.196\n")
    return largura, altura


def gerar_pontos():
    pontos = []
    x, y = para_mapa(BASE_U, BASE_V)
    pontos.append(("base", x, y, 0.0, "marca no chao, robo de costas para o laboratorio"))
    x, y = para_mapa(DIST_BANCADA, PORTA_LAB_CENTRO)
    pontos.append(("estacao_retirada", x, y, math.pi, "bancada de retirada: de frente para a porta do laboratorio"))
    minimo_u = FAIXA + 0.30 + 0.35  # longe o bastante da parede do laboratorio
    for ponto, nome, ini, larg in PORTAS:
        u = max(ini + larg / 2, minimo_u)
        x, y = para_mapa(u, DIST_PORTA)
        pontos.append((ponto, x, y, -math.pi / 2, "de frente para a porta %s" % nome))
    with open(os.path.join(NAV, "config", "pontos_corredor.yaml"), "w") as f:
        f.write("# Pontos do CORREDOR do laboratorio (P3-DX real).\n")
        f.write("# Gerado por garcom_simulation/scripts/gerar_corredor.py: mude as medidas la.\n")
        f.write("#\n")
        f.write("# (0, 0) = marca da base no chao, no meio do corredor, a %.1f m da parede do\n" % BASE_U)
        f.write("# laboratorio. x = para o fundo do corredor (frente do robo na base),\n")
        f.write("# y = para o lado do cobogo. As portas ficam do lado y negativo.\n")
        f.write("points:\n")
        for nome, x, y, yaw, obs in pontos:
            f.write("  %-17s {x: %6.2f, y: %5.2f, yaw: %7.4f}  # %s\n" % (nome + ":", x, y, yaw, obs))
        # paredes retas que o laser usa para corrigir a odometria (navigation_node)
        xa, ya = para_mapa(0.0, 0.0)
        xb, yb = para_mapa(COMPRIMENTO, LARGURA)
        f.write("\n# Paredes retas do corredor: o robo as procura no laser e corrige a direcao e a\n")
        f.write("# posicao (a odometria escorrega a cada giro). eixo y = parede ao longo de x.\n")
        f.write("# lado: false = so corrige a direcao (o cobogo tem pilares e furos).\n")
        f.write("paredes:\n")
        f.write("  - {nome: portas, eixo: y, valor: %.2f, de: %.2f, ate: %.2f, peso: 1.0, lado: true}\n" % (ya, xa, xb))
        f.write("  - {nome: cobogo, eixo: y, valor: %.2f, de: %.2f, ate: %.2f, peso: 0.5, lado: false}\n" % (yb, xa, xb))
        f.write("  - {nome: fundo,  eixo: x, valor: %.2f, de: %.2f, ate: %.2f, peso: 1.0, lado: true}\n" % (xa, ya, yb))
    return pontos


def gerar_mundo():
    """Paredes como caixas, para o simulador 2D (portas fechadas, porta do lab aberta)."""
    caixas = []

    def caixa(nome, u_a, u_b, v_a, v_b):
        xa, ya = para_mapa(u_a, v_a)
        xb, yb = para_mapa(u_b, v_b)
        caixas.append((nome, (xa + xb) / 2, (ya + yb) / 2, abs(xb - xa), abs(yb - ya)))

    fim = COMPRIMENTO + 0.5
    caixa("parede_portas", -PAREDE, fim, -PAREDE, 0.0)
    caixa("cobogo", -PAREDE, fim, LARGURA, LARGURA + PAREDE)
    lab_a, lab_b = PORTA_LAB_CENTRO - PORTA_LAB / 2, PORTA_LAB_CENTRO + PORTA_LAB / 2
    caixa("fundo_1", -PAREDE, 0.0, -PAREDE, lab_a)
    caixa("fundo_2", -PAREDE, 0.0, lab_b, LARGURA + PAREDE)
    with open(os.path.join(SIM, "config", "corredor_mundo.yaml"), "w") as f:
        f.write("# Paredes do corredor para o simulador 2D (gerado por gerar_corredor.py).\n")
        f.write("# x, y = centro da caixa; sx, sy = tamanho (m), no mesmo referencial do mapa.\n")
        f.write("caixas:\n")
        for nome, x, y, sx, sy in caixas:
            f.write("  - {nome: %s, x: %.3f, y: %.3f, sx: %.3f, sy: %.3f}\n" % (nome, x, y, sx, sy))


def main():
    w, h = gerar_mapa()
    pontos = gerar_pontos()
    gerar_mundo()
    print("Mapa do corredor: %d x %d celulas (%.1f x %.1f m)." % (w, h, w * RES, h * RES))
    for nome, x, y, yaw, obs in pontos:
        print("  %-17s x=%6.2f  y=%5.2f  (%s)" % (nome, x, y, obs))


if __name__ == "__main__":
    main()
