#!/usr/bin/env python3
"""Manda o robo ate um ponto e mostra quanto falta (teste da navegacao, sem pedidos).

  rosrun garcom_navigation ir_para.py estacao_retirada
  rosrun garcom_navigation ir_para.py mesa_2
  rosrun garcom_navigation ir_para.py base
  rosrun garcom_navigation ir_para.py parar      (cancela qualquer movimento)

Ctrl+C no meio do caminho cancela e o robo para.
"""
import sys

import actionlib
import rospy
from garcom_msgs.msg import GoToPointAction, GoToPointGoal


def main():
    # disable_signals: o Ctrl+C fica com a gente, para cancelar o movimento antes de sair
    rospy.init_node("ir_para", anonymous=True, disable_signals=True)
    args = rospy.myargv(sys.argv)[1:]
    pontos = rospy.get_param("/garcom/points", {})
    cli = actionlib.SimpleActionClient("/garcom/go_to_point", GoToPointAction)
    if not cli.wait_for_server(rospy.Duration(5.0)):
        print("A navegacao nao respondeu. O p3dx.launch (ou outro launch) esta rodando?")
        return

    if args and args[0] == "parar":
        cli.cancel_all_goals()
        rospy.sleep(0.5)
        print("Movimento cancelado.")
        return
    if not args or args[0] not in pontos:
        print("Use: rosrun garcom_navigation ir_para.py <ponto>")
        print("Pontos: " + (", ".join(sorted(pontos)) or "(nenhum carregado)"))
        return

    ponto = args[0]
    ultimo = [None]

    def feedback(fb):
        falta = round(fb.distance_remaining, 1)
        if ultimo[0] is None or abs(falta - ultimo[0]) >= 0.3:
            print("Faltam %.1f m" % falta)
            ultimo[0] = falta

    print("Indo para %s (Ctrl+C cancela)..." % ponto)
    cli.send_goal(GoToPointGoal(point_name=ponto), feedback_cb=feedback)
    try:
        while not cli.wait_for_result(rospy.Duration(0.2)):
            pass
    except KeyboardInterrupt:
        cli.cancel_all_goals()
        rospy.sleep(0.5)
        print("Cancelado: o robo parou.")
        return
    resultado = cli.get_result()
    if resultado is not None and resultado.success:
        print("Chegou em %s." % ponto)
    else:
        print("Nao chegou em %s (veja as mensagens no terminal da navegacao)." % ponto)


if __name__ == "__main__":
    main()
