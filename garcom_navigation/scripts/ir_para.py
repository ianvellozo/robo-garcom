#!/usr/bin/env python3
"""Manda o robo ate um ponto (ou um roteiro de pontos) e mostra quanto falta.
Teste da navegacao, sem pedidos.

  rosrun garcom_navigation ir_para.py estacao_retirada
  rosrun garcom_navigation ir_para.py mesa_2
  rosrun garcom_navigation ir_para.py estacao_retirada mesa_1 mesa_2 mesa_3 base   (roteiro)
  rosrun garcom_navigation ir_para.py parar      (cancela qualquer movimento)

No roteiro, o robo para 3 s em cada ponto antes de seguir.
Ctrl+C no meio do caminho cancela tudo e o robo para.
"""
import sys

import actionlib
import rospy
from garcom_msgs.msg import GoToPointAction, GoToPointGoal

PAUSA_S = 3.0  # parada em cada ponto do roteiro


def ir(cli, ponto):
    """Vai ate um ponto. Devolve True se chegou."""
    ultimo = [None]

    def feedback(fb):
        falta = round(fb.distance_remaining, 1)
        if ultimo[0] is None or abs(falta - ultimo[0]) >= 0.3:
            print("Faltam %.1f m" % falta)
            ultimo[0] = falta

    print("Indo para %s (Ctrl+C cancela)..." % ponto)
    cli.send_goal(GoToPointGoal(point_name=ponto), feedback_cb=feedback)
    while not cli.wait_for_result(rospy.Duration(0.2)):
        pass
    resultado = cli.get_result()
    if resultado is not None and resultado.success:
        print("Chegou em %s." % ponto)
        return True
    print("Nao chegou em %s (veja as mensagens no terminal da navegacao)." % ponto)
    return False


def main():
    # disable_signals: o Ctrl+C fica com a gente, para cancelar o movimento antes de sair
    rospy.init_node("ir_para", anonymous=True, disable_signals=True)
    args = rospy.myargv(sys.argv)[1:]
    pontos = rospy.get_param("/garcom/points", {})
    cli = actionlib.SimpleActionClient("/garcom/go_to_point", GoToPointAction)
    if not cli.wait_for_server(rospy.Duration(5.0)):
        print("A navegacao nao respondeu. O p3dx.launch (ou outro launch) esta rodando?")
        sys.exit(1)

    if args and args[0] == "parar":
        cli.cancel_all_goals()
        rospy.sleep(0.5)
        print("Movimento cancelado.")
        return
    desconhecidos = [a for a in args if a not in pontos]
    if not args or desconhecidos:
        if desconhecidos:
            print("Ponto desconhecido: %s" % ", ".join(desconhecidos))
        print("Use: rosrun garcom_navigation ir_para.py <ponto> [<ponto> ...]")
        print("Pontos: " + (", ".join(sorted(pontos)) or "(nenhum carregado)"))
        sys.exit(1)

    try:
        for i, ponto in enumerate(args):
            if not ir(cli, ponto):
                print("Roteiro interrompido.")
                sys.exit(1)
            if i < len(args) - 1:
                rospy.sleep(PAUSA_S)
        if len(args) > 1:
            print("Roteiro completo: %s." % " -> ".join(args))
    except KeyboardInterrupt:
        cli.cancel_all_goals()
        rospy.sleep(0.5)
        print("Cancelado: o robo parou.")
        sys.exit(1)


if __name__ == "__main__":
    main()
