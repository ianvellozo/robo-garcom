# Guia da equipe: como começar e o que cada um faz

Este guia é para quem nunca mexeu com ROS, Linux ou Git. Siga na ordem.

**Resumo:** o sistema inteiro já roda. Cada parte do robô é um programa separado (um "nó"). Desde 21/10 a navegação também é de verdade: o robô planeja a rota com A\*, anda pelo restaurante no Gazebo (ou num simulador 2D leve) e para ou desvia quando o laser vê alguém no caminho.

---

## 1. ROS em 2 minutos (com o exemplo do restaurante)

| No ROS | No restaurante | No nosso projeto |
| --- | --- | --- |
| **Nó** (um programa pequeno) | Um funcionário | `interface`, `order_queue`, `navigation`... |
| **Mensagem** (formato combinado) | A comanda | `Order`: número, mesa, itens e hora do pedido |
| **Tópico** (canal com nome) | O trilho onde se pendura a comanda | `/garcom/orders`: a mesa "pendura" o pedido ali |
| **Serviço** (pergunta e resposta) | "Tem croissant?" → "Tem" | `/garcom/check_stock`: a fila pergunta ao estoque |
| **Ação** (tarefa demorada) | "Leva isso na mesa 2" | `/garcom/go_to_point`: "vá até a mesa_2" |
| **roscore** | A central que apresenta todo mundo | Precisa estar ligado antes de tudo |

## 2. Como um pedido anda pelo sistema

1. Na **tela da mesa** (no navegador), o cliente escolhe os itens. O pedido sai em `/garcom/orders`.
2. A **fila** pede ao **estoque** para reservar os itens. Se faltar algum, o pedido é recusado.
3. A fila controla o **prazo máximo de entrega**: avisa quando o pedido passa de 70% do prazo e marca como atrasado se passar do prazo.
4. O **gerente de missões** monta uma **viagem**: pega os pedidos mais urgentes que cabem na bandeja (até 8 itens e 5 mesas), soma os itens por bancada e escolhe a melhor ordem de paradas, equilibrando a mesa mais perto e o pedido mais atrasado. Enquanto o robô ainda está nas bancadas, pedido novo que cabe na bandeja entra na mesma viagem.
5. Para cada parada, a **navegação** calcula a rota com A\* no mapa e leva o robô até lá, de olho no laser.
6. Em cada bancada, a **tela da bancada** mostra o total ("2 × Café, 3 × Suco") e como separar por mesa. O funcionário monta e aperta **Bandeja pronta**. Se entrou pedido novo enquanto o robô estava ali, aparece logo em seguida uma comanda extra marcada com "+ itens".
7. O robô entrega mesa por mesa. Se tiver mais pedidos esperando, já sai para a próxima viagem; se não, volta para a base. Cada mudança de estado do pedido sai em `/garcom/order_status`.

| Nó | Responsável | Hoje |
| --- | --- | --- |
| `order_queue` (fila e prazos) | Ian | Pronto |
| `mission_manager` (viagens e ordem das paradas) | Ian | Pronto |
| `stock_server` (estoque) | Ian | Pronto |
| `web_server` (telas da mesa e da bancada no navegador) | Ian | Pronto |
| `interface` e `station_panel` (as mesmas telas no terminal) | Ian | Pronto |
| `navigation` (A\*, controle, parada e desvio) | Ana | Pronto no Gazebo e no simulador 2D |
| Gazebo (`mundo.launch`) e `simulador_2d` | Ana | Pronto |

A leitura de marcadores ArUco foi retirada do projeto, com o aval do professor, depois que a Mariana saiu da disciplina. A tela da estação ocupa esse lugar.

---

## 3. Instalar (só na primeira vez)

Precisa de **Ubuntu 20.04 com ROS Noetic**. Se você já tem, pule para o passo 4.

**No Windows (WSL):** abra o PowerShell como administrador e rode:

```
wsl --install -d Ubuntu-20.04 --web-download
```

Reinicie se pedir, abra "Ubuntu 20.04" no menu Iniciar e crie usuário e senha (a senha não aparece enquanto você digita, é normal).

**ROS Noetic:** no terminal do Ubuntu, cole esta linha inteira (no terminal, colar é com o **botão direito** do mouse ou Ctrl+Shift+V) e digite a senha:

```bash
sudo apt update && sudo apt install -y curl git && curl -L -o /tmp/ros-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/1.2.0/ros-apt-source_1.2.0.focal_all.deb" && sudo dpkg -i /tmp/ros-apt-source.deb && sudo apt update && sudo apt install -y ros-noetic-desktop-full && echo "source /opt/ros/noetic/setup.bash" >> ~/.bashrc && echo 'export ROS_HOSTNAME=localhost' >> ~/.bashrc && echo 'export ROS_MASTER_URI=http://localhost:11311' >> ~/.bashrc && source ~/.bashrc
```

Leva de 20 a 40 minutos. No final, `rosversion -d` tem que mostrar `noetic`. O `desktop-full` já traz o Gazebo e o RViz.

## 4. Baixar o projeto e compilar

```bash
mkdir -p ~/catkin_ws/src && cd ~/catkin_ws/src && git clone https://github.com/ianvellozo/robo-garcom.git robo-garcom && cd ~/catkin_ws && catkin_make && echo "source ~/catkin_ws/devel/setup.bash" >> ~/.bashrc && source ~/.bashrc
```

No final do `catkin_make` tem que aparecer `[100%]`, sem erro em vermelho.

**Para pegar as atualizações** (faça sempre antes de começar a mexer):

```bash
cd ~/catkin_ws/src/robo-garcom && git stash && git pull && cd ~/catkin_ws && catkin_make && source devel/setup.bash
```

## 5. Rodar

Escolha um dos três. Todos sobem o sistema inteiro; para parar, aperte **Ctrl+C**.

| Comando | O que abre |
| --- | --- |
| `roslaunch garcom_bringup gazebo.launch` | **Gazebo** com o restaurante e o P3-DX, mais o **RViz** mostrando o mapa, o laser (pontinhos vermelhos) e a rota A\* (linha amarela). A primeira abertura do Gazebo pode levar 1 ou 2 minutos. |
| `roslaunch garcom_bringup sim2d.launch` | **Simulador 2D leve** (sem Gazebo) e o RViz. O robô anda de verdade, com odometria e laser. Bom para testar rápido ou em computador fraco. |
| `roslaunch garcom_bringup sim.launch` | **Sem robô**: a viagem é só um tempo de espera. Serve para mexer nas telas, na fila e no estoque. |

Os pedidos aparecem sozinhos (um a cada 20 ou 30 s) e a bandeja é confirmada sozinha. Para você fazer tudo pelas telas, acrescente `auto_orders:=false auto_pickup:=false` no fim do comando e abra no navegador:

- http://localhost:8080/mesa (cliente)
- http://localhost:8080/bancada (funcionário)

**Testar a parada e o desvio:** com o Gazebo ou o simulador 2D rodando, abra **outro terminal** e rode:

| Comando | O que acontece |
| --- | --- |
| `rosrun garcom_simulation obstaculo.py` | Aparece um cliente em pé na rota, 1,5 m à frente do robô. Ele vê pelo laser e desvia sem precisar parar. |
| `rosrun garcom_simulation obstaculo.py frente 0.8` | O cliente aparece bem perto: o robô freia na hora, depois acha outro caminho. |
| `rosrun garcom_simulation obstaculo.py 8 0` | Cliente no ponto x = 8, y = 0 (é onde o robô para para atender a mesa 9). Se o robô estiver indo para lá, ele para antes e espera. |
| `rosrun garcom_simulation obstaculo.py tempo 30` | O cliente fica 30 s. Sem isso ele vai embora sozinho em 15 s, como uma pessoa de verdade (`tempo 0` = fica até tirar). |
| `rosrun garcom_simulation obstaculo.py tirar` | Tira todos os clientes; o robô continua. |

No Gazebo também dá para pôr uma caixa na frente do robô pelo menu de cima (cubo) e arrastar.

Outros jeitos de rodar:

| Para... | Rode |
| --- | --- |
| Ver os alertas de prazo | `roslaunch garcom_bringup sim.launch deadline_s:=30 order_period_s:=5` |
| Gazebo sem RViz (mais leve) | `roslaunch garcom_bringup gazebo.launch rviz:=false` |
| Só o restaurante no Gazebo, andando pelo teclado | `roslaunch garcom_simulation mundo.launch` e, em outro terminal, `rosrun teleop_twist_keyboard teleop_twist_keyboard.py` (instale com `sudo apt install ros-noetic-teleop-twist-keyboard`) |
| Fazer os pedidos pelo terminal | `rosrun garcom_interface interface_node.py` (com `auto_orders:=false`) |
| Repor um item | `rosservice call /garcom/restock "{item: 'rosquinha', quantity: 5}"` |
| Ver o "organograma" dos nós | `rqt_graph` em outro terminal |

---

## 6. Parte da Ana: simulação e navegação

Pronto no Gazebo, no simulador 2D e com launch para o P3-DX real (fim desta seção).

### Arquivos

| Arquivo | O que tem |
| --- | --- |
| `garcom_navigation/config/pontos.yaml` | Onde o robô **para** em cada mesa, bancada e base, e para onde fica virado |
| `garcom_simulation/config/restaurante.yaml` | Medidas do salão, das mesas, das cadeiras e das bancadas |
| `garcom_simulation/scripts/gerar_mundo.py` | Gera o mundo do Gazebo (`worlds/restaurante.world`) e o mapa (`garcom_navigation/maps/restaurante.pgm` e `.yaml`) a partir dos dois arquivos acima |
| `garcom_simulation/urdf/p3dx_garcom.urdf.xacro` | O P3-DX: rodas, roda boba, laser na frente e bandeja. Usa os plugins da aula 7 (`libgazebo_ros_diff_drive.so` e `libgazebo_ros_laser.so`) |
| `garcom_simulation/scripts/simulador_2d.py` | Simulador leve: mesmo restaurante, mesmos tópicos (`/cmd_vel`, `/odom`, `/scan`) |
| `garcom_simulation/scripts/obstaculo.py` | Põe e tira clientes em pé (Gazebo e simulador 2D) |
| `garcom_navigation/scripts/planejador.py` | Lê o mapa, calcula a margem de segurança e roda o A\* |
| `garcom_navigation/scripts/navigation_node.py` | Recebe "vá até mesa_2", segue a rota e cuida dos obstáculos |
| `garcom_navigation/config/navegacao.yaml` | Velocidade, aceleração, margem de segurança e distâncias de parada |

Cada mesa fica 75 cm à frente do ponto onde o robô para (na direção do `yaw` do ponto), com uma cadeira de cada lado. Por isso, **mudou o `pontos.yaml`, rode `rosrun garcom_simulation gerar_mundo.py`**: o mundo do Gazebo e o mapa acompanham.

### Como a navegação funciona

1. **Mapa:** quadradinhos de 5 cm, cada um livre, ocupado ou desconhecido. Para cada quadradinho o planejador calcula a distância até o móvel mais perto.
2. **Margem de segurança:** o centro do robô nunca chega a menos de 30 cm de um móvel (proibido). Entre 30 e 70 cm pode passar, mas custa mais, então o A\* prefere o meio dos corredores.
3. **A\*:** busca em 8 direções a rota de menor custo até o ponto. Depois corta os zigue-zagues em linha reta quando dá. Leva menos de 0,1 s.
4. **Controle:** o robô persegue um ponto da rota 50 cm à frente (*pure pursuit*), lendo a posição em `/odom` e mandando velocidade em `/cmd_vel`. Acelera devagar (0,4 m/s²) por causa da bandeja, chega devagar e no fim gira para ficar de frente para a mesa.
5. **Laser e obstáculos:** a cada leitura do laser, o robô confere o "corredor" que ele vai ocupar nos próximos metros da rota:
   - algo **novo** (que não está no mapa) encostando na rota mais à frente: marca no mapa e **replaneja** antes de chegar perto (desvio);
   - algo a menos de 1,2 m: **desacelera**;
   - algo a menos de 45 cm do para-choque: **para** (freio forte);
   - parado há 3 s e o obstáculo continua: marca no mapa e procura **outro caminho**;
   - sem outro caminho (por exemplo, a pessoa está no ponto da mesa): **espera** ela sair e segue;
   - alguém encostado na frente (a menos de 15 cm do para-choque): **dá ré** devagar, até 40 cm. Como o laser só vê a frente, antes ele confere no mapa se atrás está livre.

   As marcas somem depois de 20 s ou quando o laser olha de novo e não vê mais nada lá. Pessoas ganham 15 cm a mais de margem que os móveis.
6. **Estado:** a navegação publica em `/garcom/nav_state` se está `andando`, `desviando`, `obstaculo` (parado), `recuando` (dando ré), `sem_caminho` (esperando) ou `parado`. As telas da bancada e da mesa mostram o aviso.

### No P3-DX real: demonstração no corredor do laboratório

O robô atende o corredor em frente ao laboratório. A **bancada de retirada** é a porta do laboratório, e as **mesas** são três portas do corredor: Nupesp (mesa 1), a branca (mesa 2) e a de madeira (mesa 3).

![Mapa do corredor](img/corredor_mapa.png)

O mapa sai das medidas feitas no corredor (`garcom_simulation/scripts/gerar_corredor.py`): 3,30 m de largura, 8,60 m entre a porta do Nupesp e a branca e 2,90 m entre a branca e a de madeira. Não tem AMCL, então a posição vem só da odometria, e o mapa é desenhado a partir da **base**: o (0, 0) é a marca no chão, no meio do corredor, a 2,5 m da parede do laboratório, com o robô de costas para o laboratório. Junto das paredes há uma faixa de segurança de 25 cm (cinza): o robô não entra nela e, se a odometria escorregar um pouco, a parede de verdade continua dentro da faixa, então o laser não a confunde com uma pessoa. No simulador, o robô colocado 15 cm fora da marca e 2° torto ainda fez a viagem inteira sem encostar em nada.

**Marcas no chão (fita):**

| Ponto | Onde |
| --- | --- |
| Base | Meio do corredor, a 2,5 m da parede do laboratório |
| Bancada de retirada | 1 m em frente ao meio da porta do laboratório (a porta fica no canto do cobogó: o meio dela está a 2,25 m da parede das portas) |
| Mesa 1 (Nupesp) | 1 m em frente à porta do Nupesp, a 0,9 m da parede do laboratório |
| Mesa 2 (porta branca) | 1 m em frente ao meio da porta branca (10,05 m da parede do laboratório) |
| Mesa 3 (porta de madeira) | 1 m em frente ao meio da porta de madeira (13,65 m da parede do laboratório) |

Se alguma medida não bater, mude no `gerar_corredor.py` e rode `rosrun garcom_simulation gerar_corredor.py`.

**Passo a passo:**

1. Ligar o robô e plugar no notebook o cabo USB-serial do robô (porta **SERIAL** do painel) e **depois** o do laser. Na máquina virtual, passar os dois em **Dispositivos → USB**. Conferir com `ls /dev/ttyUSB*` (robô = `ttyUSB0`, laser = `ttyUSB1`) e dar `sudo chmod 777 /dev/ttyUSB*`.
2. Em terminais separados, como na aula do Pioneer: `roscore`, `rosrun rosaria RosAria _port:=/dev/ttyUSB0` e `rosrun sicktoolbox_wrapper sicklms _port:=/dev/ttyUSB1 _baud:=19200 _connect_delay:=30`.
3. Pôr o robô na marca da **base**, de costas para o laboratório, e reiniciar o RosAria (Ctrl+C e rodar de novo). Repetir isso antes de cada gravação.
4. Teste ponto a ponto: `roslaunch garcom_bringup p3dx.launch drivers:=false sistema:=false rviz:=true` e, em outro terminal, `rosrun garcom_navigation ir_para.py estacao_retirada` (depois `mesa_1`, `mesa_2`, `mesa_3`, `base`). Ctrl+C cancela.
5. Sistema completo: `roslaunch garcom_bringup p3dx.launch drivers:=false rviz:=true` e abrir `http://localhost:8080/mesa` e `/bancada`. Com `auto_pickup:=false`, a coleta é confirmada na tela da bancada.

Para ensaiar em casa, sem robô: `roslaunch garcom_bringup sim2d_corredor.launch` (mesmo mapa, mesmos pontos e mesmos ajustes do P3-DX real).

| Arquivo | O que tem |
| --- | --- |
| `garcom_bringup/launch/p3dx.launch` | Sobe tudo no robô real. Opções: `drivers` (liga RosAria e laser junto), `sistema`, `rviz`, `laser_invertido`, `auto_pickup` |
| `garcom_simulation/scripts/gerar_corredor.py` | Medidas do corredor; gera o mapa, os pontos e as paredes do simulador |
| `garcom_navigation/config/pontos_corredor.yaml` | Base, bancada de retirada e 3 mesas, em metros a partir da base |
| `garcom_stock/config/cardapio_corredor.yaml` | Mesmo cardápio, tudo saindo da bancada de retirada |
| `garcom_navigation/config/navegacao_p3dx.yaml` | Mais devagar que no Gazebo (0,25 m/s) e parada a 50 cm |
| `garcom_navigation/scripts/ir_para.py` | Manda o robô a um ponto e mostra quanto falta |

Cuidados:
- Sempre alguém perto do robô. Para parar: Ctrl+C no terminal do launch ou `rosrun garcom_navigation ir_para.py parar`.
- Se o laser parar de mandar leituras por 1 s, o robô para sozinho (aviso "o laser não está respondendo").
- Se uma pessoa à esquerda do robô aparecer à direita no RViz, o laser está de cabeça para baixo: use `laser_invertido:=true`.
- USB na máquina virtual: `sudo usermod -aG dialout $USER` (e reiniciar) acaba com o `chmod`; `ls /dev/serial/by-id/` mostra nomes fixos para cada cabo, que não mudam quando ele é reconectado.
- A área livre do laboratório (cerca virtual de 6 × 4 m, `pontos_laboratorio.yaml` e `maps/laboratorio.yaml`) continua disponível para testes.
- Próximos passos: mapa de verdade com o `gmapping` e localização com o AMCL, para corrigir o erro da odometria em percursos longos.

---

## 7. Enviar o seu código para o GitHub

Antes, mande o seu **nome de usuário do GitHub** para o Ian adicionar você como colaboradora. Você recebe um convite por e-mail; é só aceitar.

**Jeito mais fácil (pelo site):**

1. No GitHub, abra o arquivo que você mudou (ex.: `garcom_navigation/config/pontos.yaml`).
2. Clique no **lápis** (Edit), apague tudo, cole o seu código novo e clique em **Commit changes**.
3. Arquivo novo: entre na pasta certa no site e use **Add file → Upload files**.

**Pelo terminal (git):** funciona depois que você cria um token em GitHub → Settings → Developer settings → Personal access tokens → **Tokens (classic)**, marcando a permissão `repo`. Quando o `git push` pedir a senha, cole o token.

```bash
cd ~/catkin_ws/src/robo-garcom
git add -A
git commit -m "Descreva o que você fez"
git pull --rebase
git push
```

Cada um mexe só nos próprios arquivos, assim ninguém atrapalha o outro.

---

## 8. Problemas comuns

| Problema | Solução |
| --- | --- |
| `roscore` trava depois de "Done checking log file disk usage" | Rode `echo 'export ROS_HOSTNAME=localhost' >> ~/.bashrc && echo 'export ROS_MASTER_URI=http://localhost:11311' >> ~/.bashrc` e abra o terminal de novo |
| "Failed to contact master" | O `roscore` (ou o `roslaunch`) não está rodando em outro terminal |
| `rosrun` "não é reconhecido" | Você está no PowerShell, não no Ubuntu. Digite `wsl` ou abra "Ubuntu 20.04" |
| Ctrl+V não cola no terminal | Use o botão direito do mouse ou Ctrl+Shift+V |
| "is neither a launch file in package" ou "package not found" | Rode `source ~/catkin_ws/devel/setup.bash` (ou abra um terminal novo) |
| Nó Python não abre ("cannot launch node") | `chmod +x ~/catkin_ws/src/robo-garcom/*/scripts/*.py` |
| Erro com mensagens (`garcom_msgs`) depois de atualizar | Rode `catkin_make` de novo |
| "Address already in use" (porta 8080) | Já tem outro `roslaunch` rodando. Feche o outro, ou use `web_port:=8081` e abra http://localhost:8081 |
| A tela diz "Sem conexão com o robô" | O `roslaunch` não está rodando ou foi fechado |
| Gazebo abre preto, trava ou fecha sozinho | Feche tudo e rode com o desenho por software: `LIBGL_ALWAYS_SOFTWARE=1 roslaunch garcom_bringup gazebo.launch`. Se continuar pesado, use `gui:=false` (o Gazebo roda escondido e o RViz mostra tudo) ou o `sim2d.launch` |
| Gazebo demora muito para abrir na primeira vez | É normal: ele procura modelos na internet. Espere 1 ou 2 minutos |
| "Sem odometria: confira o topico /odom" | O Gazebo (ou o simulador 2D) ainda não subiu. Espere ou confira se o robô apareceu no mundo |
| O robô fica girando ou não sai do lugar | Confira se não tem cliente de teste esquecido no caminho: `rosrun garcom_simulation obstaculo.py tirar` |
