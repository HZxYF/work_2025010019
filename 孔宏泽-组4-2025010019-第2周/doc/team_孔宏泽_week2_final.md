# 第 2 周实习报告

姓名：孔宏泽　　组号：组 4　　学号：2025010019　　周次：第 2 周

提交日期：2026 年 12 月 7 日

实习方向：基于小车的定点巡检与拍照

GitHub 仓库：<https://github.com/HZxYF/work_2025010019>

本文件夹里 code 放源码，doc 放这份报告，imgs 放截图。

---

## 开头先说清楚这周干了什么

这周的任务是 Linux 命令、Python、装 ROS，然后用 ROS 控制小乌龟。我按任务书的顺序一条条做的：

1. 练 Linux 基础命令（文件操作、grep、装软件、看进程）
2. 写两个 Python 小程序
3. 装 ROS Noetic 并验证
4. 建 catkin 工作空间，写功能包，做一个发布者和一个订阅者
5. 用三种方式控制 turtlesim 小乌龟

附加题（多乌龟）我没做完，原因写在最后。

环境是 Ubuntu 20.04.6 LTS，装在 VMware 虚拟机里，我给了 4G 内存、2 个 CPU 核、40G 硬盘。选虚拟机是因为装 ROS 要敲很多 apt，虚拟机出了问题拍快照回滚就行，不用怕把上周做的双系统弄坏。ROS 版本是 Noetic，ros_comm 1.17.4；Python 是系统自带的 3.8.10。

下面按任务顺序写，每一步我都留了命令，照着敲就能复现。

---

## 一、Linux 基础命令

### 1.1 建文件、复制、改名、删除

先在 home 下建个练习目录，把常用文件操作走一遍。

```
mkdir -p Week2/task1
cd Week2/task1
touch file1.txt
echo "Linux file demo" > file1.txt
cp file1.txt file2.txt
mv file2.txt file3.txt
ls -l
rm file1.txt
ls -l
```

`touch` 建空文件，`echo >` 往文件里写内容（会覆盖原有内容）。`cp` 是复制，`mv` 在同一目录下用就是改名。最后用 `ls -l` 看文件详情：权限、属主、大小、时间。

![文件操作](../imgs/01-task1-fs.png)

从截图里能看到，`ls -l` 第一次列出 file1.txt 和 file3.txt 两个，`rm` 之后再列就只剩 file3.txt 了。

### 1.2 grep 搜内容

`grep` 是在文件内容里找关键字。我建了两层目录来试递归搜索：

```
echo "TODO learn grep command" > note1.txt
mkdir -p sub
echo "TODO practice recursive search" > sub/note2.txt
echo "nothing interesting here" > sub/note3.txt

grep -rn TODO .
grep -n TODO note1.txt
```

![grep 搜索](../imgs/02-task1-grep.png)

`-r` 和 `-n` 的作用在截图里能直接对比出来：

`-r` 是递归，所以 `sub/note2.txt` 也搜到了。如果不加 `-r`，子目录里的内容搜不到。

`-n` 是显示行号。所以输出是 `./note1.txt:1:TODO learn grep command` 这种格式，冒号中间那个 `1` 就是行号。

最后一条 `grep -n TODO note1.txt` 因为只搜单个文件，输出里就没有文件名前缀了，直接是 `1:TODO ...`。

### 1.3 用 apt 装软件

装一个叫 cowsay 的软件（会在终端里画个说话的牛），验证方法是用 `dpkg -l` 查。

```
sudo apt install -y cowsay
dpkg -l | grep cowsay
cowsay "ROS Week2 is ready"
which cowsay
```

![apt 安装](../imgs/03-task1-apt.png)

截图上半部分是 apt 从清华源下载、解包、配置的过程，中间 `dpkg -l | grep cowsay` 输出了一行，开头是 `ii`。

`ii` 这两个字母要理解一下：第一个 `i` 表示"想装"，第二个 `i` 表示"已装好"。如果显示 `rc` 就是删了但配置还在，`un` 是没装。

最后 `cowsay` 真的画出一头牛，`which` 显示它装在 `/usr/games/cowsay`。

### 1.4 看进程和杀进程

开一个后台的长命令，用 ps 找到它，再用 kill 杀掉。

```
sleep 300 &
ps aux | grep sleep
kill -9 $(pgrep -x sleep)
ps aux | grep sleep
```

![进程管理](../imgs/04-task1-ps.png)

`sleep 300 &` 后面的 `&` 表示放后台跑，shell 会立刻返回一个 `[1] 36996`，这个数字就是进程号。

`ps aux` 列出所有进程，管道给 grep 过滤。要注意结果里总会多一行 `grep --color=auto sleep`，因为 grep 自己也是个进程。

`kill -9` 的 `-9` 是发 SIGKILL，强制结束，程序没法拒绝。不加数字就是 SIGTERM，程序可以先做点收尾再退。

杀掉以后 shell 会提示 `[1]+ Killed`，这是作业控制的消息，说明后台那个任务没了。再 `ps aux | grep sleep` 就只剩 grep 自己那一行。

---

## 二、Python 小练习

### 2.1 输出一句话

新建 `hello.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

print("Hello, Python!")
```

跑 `python3 hello.py`：

![hello.py](../imgs/05-task2-hello.png)

### 2.2 两个整数求和

新建 `sum.py`。这里要注意 `input()` 拿到的是字符串，直接相加会拼成字符串，所以必须用 `int()` 转一下。

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

num1 = input("Enter first integer: ")
int1 = int(num1)

num2 = input("Enter second integer: ")
int2 = int(num2)

total = int1 + int2
print(f"{int1} + {int2} = {total}")
```

第一次运行，输入 2 和 3：

![求和 2 和 3](../imgs/06-task2-sum-2-3.png)

第二次运行，输入 -2 和 5：

![求和 -2 和 5](../imgs/07-task2-sum-neg2-5.png)

两组输入输出的实际结果如下，和任务书预期一致：

- 第一次：输入 2、3，输出 `2 + 3 = 5`
- 第二次：输入 -2、5，输出 `-2 + 5 = 3`

顺带记一下为什么字符串相加会出错：如果不写 `int()`，`"2" + "3"` 得到的是 `"23"`，不是 5。负数也没问题，`int("-2")` 能正确解析成 -2。

---

## 三、装 ROS Noetic

### 3.1 安装步骤

ROS Noetic 只支持 Ubuntu 20.04，版本对不上装不了。我按下面五步做的。

第一步，把 apt 源换成清华镜像，不然下载会很慢：

```
sudo sed -i 's|http://archive.ubuntu.com|https://mirrors.tuna.tsinghua.edu.cn|g' /etc/apt/sources.list
sudo sed -i 's|http://security.ubuntu.com|https://mirrors.tuna.tsinghua.edu.cn|g' /etc/apt/sources.list
sudo apt update
```

第二步，装几个基础工具：

```
sudo apt install -y curl gnupg2 lsb-release ca-certificates
```

第三步，加 ROS 的软件源：

```
echo "deb http://mirrors.tuna.tsinghua.edu.cn/ros/ubuntu focal main" \
  | sudo tee /etc/apt/sources.list.d/ros-latest.list
```

第四步，导入 ROS 的公钥。这一步我一开始没做对，后面第七节专门写。

`curl` 把公钥下载下来，注意要下成二进制格式放进 `/usr/share/keyrings/`：

```
curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /tmp/ros-key.gpg
sudo cp /tmp/ros-key.gpg /usr/share/keyrings/ros-archive-keyring.gpg
```

然后把软件源改成带 `signed-by` 的写法，让它知道用哪个公钥来验：

```
echo "deb [signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
http://mirrors.tuna.tsinghua.edu.cn/ros/ubuntu focal main" \
  | sudo tee /etc/apt/sources.list.d/ros-latest.list
```

第五步，正式安装，装完初始化 rosdep、配环境变量：

```
sudo apt update
sudo apt install -y ros-noetic-desktop-full
sudo rosdep init
rosdep update
echo "source /opt/ros/noetic/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

装完可以这样确认装上了：

```
apt-cache policy ros-noetic-desktop-full
ls /opt/ros/
which roscore
```

能看到候选版本号、`/opt/ros/` 下面有 `noetic`、`which roscore` 指向 `/opt/ros/noetic/bin/roscore`，就说明装好了。

### 3.2 启动 roscore

```
roscore
```

![roscore](../imgs/08-task3-roscore.png)

启动成功的话能看到 `started roscore at http://ubuntu-virtual-machine:11311/`，还有 `ros_comm version 1.17.4`、`/rosdistro: noetic`，最后一行是 `started core service [/rosout]`。

`roscore` 其实一次启动了三样东西：ROS Master（负责节点注册和互相查找，占 11311 端口）、参数服务器（存全局参数）、还有 rosout（专门收集日志的节点）。

所以顺序很重要，任何节点都得等 roscore 起来才能跑，不然会报连不上 master。

### 3.3 看节点列表

```
rosnode list
rosnode info /rosout
```

![rosnode](../imgs/09-task3-rosnode.png)

刚启动 roscore 的时候，`rosnode list` 只有一个 `/rosout`，因为除了核心节点没别的在跑。

### 3.4 看环境变量

```
env | grep ROS
```

![环境变量](../imgs/10-task3-env.png)

截图里有一串 ROS 开头的变量，几个主要的含义：

`ROS_VERSION` 是 1，表示 ROS 1（ROS 2 是另一个体系）。

`ROS_DISTRO` 是 noetic，发行版代号。

`ROS_PYTHON_VERSION` 是 3。

`ROS_PACKAGE_PATH` 是 `/opt/ros/noetic/share`，`rosrun` 找包就是靠它。这个变量后面还会用到，因为建了自己的工作空间之后必须把它加进去。

`ROS_MASTER_URI` 是 `http://localhost:11311`，指向 master 的地址。

`source setup.bash` 干的事其实就是把上面这些变量塞进当前终端。所以开新终端不 source 的话，ros 命令一个都用不了。

---

## 四、catkin 工作空间和功能包

### 4.1 建工作空间并编译

catkin 工作空间有固定结构，`src` 放源码，`build` 放编译中间文件，`devel` 放编译产出的环境脚本，`install` 是装到系统里用的（平时不怎么用）。

```
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src
catkin_init_workspace
cd ~/catkin_ws
catkin_make
```

![catkin_make](../imgs/11-task4-catkin.png)

截图里能看到它遍历到了 `beginner_tutorials` 这个包，然后 `Configuring done`、`Generating done`，再跑 `make -j2`，最后回到提示符。

`src` 以外的那三个目录都是编译生成的，删了重新 `catkin_make` 就回来了，所以不用备份。

### 4.2 建功能包

```
cd ~/catkin_ws/src
catkin_create_pkg beginner_tutorials std_msgs rospy roscpp geometry_msgs
```

![创建功能包](../imgs/12-task4-package.png)

这条命令会生成一个 `beginner_tutorials` 目录，里面有 `CMakeLists.txt`、`package.xml`、`include/`、`src/`。

后面跟着的那几个是依赖。`rospy` 是 Python 的客户端库，这周写的节点全用它；`roscpp` 是 C++ 的，这周没用但先留着；`std_msgs` 提供 `String` 这种标准消息；`geometry_msgs` 提供速度、位姿这类几何消息。

`include/` 和 `src/` 是给 C++ 用的，Python 节点要自己建个 `scripts` 目录放：

```
mkdir -p beginner_tutorials/scripts
cd beginner_tutorials/scripts
chmod +x *.py
```

![脚本目录](../imgs/13-task4-scripts.png)

截图里四个 py 文件前面显示 `-rwxrwxr-x`，`x` 就说明可执行了。这一步漏了后面 `rosrun` 会直接报权限错误。

### 4.3 第一个节点

`scripts/hello_ros.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy


def main():
    rospy.init_node('hello_ros')

    rospy.loginfo("Hello, ROS!")
    rospy.loginfo("节点名称: %s", rospy.get_name())
    rospy.loginfo("ROS 版本: %s", rospy.get_param('/rosdistro', 'noetic'))

    rospy.spin()


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
```

跑起来：

```
rosrun beginner_tutorials hello_ros.py
```

![hello_ros 运行](../imgs/14-task4-hello-ros.png)

输出三行 INFO，节点名是 `/hello_ros`。

这里有个点要注意：`rospy.loginfo` 打印的内容会同时去三个地方。一是终端，二是 `~/.ros/log` 下面的日志文件，三是 `/rosout` 这个话题。所以别人用 `rostopic echo /rosout` 也能收到你打的东西。

最后的 `rospy.spin()` 必须写，它让程序停在这里等回调或者 Ctrl+C。不写的话函数跑完脚本就退出了，节点立刻就没了。

### 4.4 发布者

`scripts/talker.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
from std_msgs.msg import String


def talker():
    pub = rospy.Publisher('chatter', String, queue_size=10)
    rospy.init_node('talker', anonymous=True)

    rate = rospy.Rate(10)

    while not rospy.is_shutdown():
        hello_str = "hello world %s" % rospy.get_time()
        rospy.loginfo(hello_str)
        pub.publish(hello_str)
        rate.sleep()


if __name__ == '__main__':
    try:
        talker()
    except rospy.ROSInterruptException:
        pass
```

![talker](../imgs/15-task4-talker.png)

跑起来就是每 0.1 秒打一行 `hello world 时间戳`，刷得挺快。

几个参数说一下。`Publisher('chatter', String, queue_size=10)` 意思是往 `chatter` 这个话题发 `std_msgs/String` 类型的消息，`queue_size=10` 是说如果订阅者处理不过来，最多帮它存 10 条，超出的旧的就被丢掉。

`rospy.Rate(10)` 配 `rate.sleep()` 是一对，控制循环一秒转 10 次。

`rospy.is_shutdown()` 和 Ctrl+C 的关系：按了 Ctrl+C，ROS 会触发 shutdown，这个函数就返回 True，while 循环退出，程序结束。

### 4.5 订阅者

`scripts/listener.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
from std_msgs.msg import String


def callback(data):
    rospy.loginfo(rospy.get_caller_id() + "I heard %s", data.data)


def listener():
    rospy.init_node('listener', anonymous=True)
    rospy.Subscriber("chatter", String, callback)
    rospy.spin()


if __name__ == '__main__':
    listener()
```

![listener](../imgs/16-task4-listener.png)

订阅是回调形式的，每来一条消息就调一次 `callback`。所以最后的 `rospy.spin()` 更不能省，不写的话 `listener()` 执行完直接退出，永远收不到消息。

### 4.6 三个终端一起跑

要开三个终端，顺序不能乱：

终端一敲 `roscore`。

终端二敲 `rosrun beginner_tutorials talker.py`。

终端三敲 `rosrun beginner_tutorials listener.py`。

数据就是这么走的：talker 往 `/chatter` 发，listener 从 `/chatter` 收。两边谁也不认识谁，中间靠 master 牵线。

### 4.7 补 CMakeLists.txt

在 `beginner_tutorials/CMakeLists.txt` 最后加一段：

```cmake
catkin_install_python(PROGRAMS
  scripts/hello_ros.py
  scripts/talker.py
  scripts/listener.py
  scripts/draw_circle.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
```

![CMakeLists 补充](../imgs/17-task4-cmakelists.png)

这一行的作用是：以后用 `catkin_make install` 装这个包的时候，把 scripts 下面这几个 py 一起装上，而且会自动给执行权限，省得部署的时候忘了 chmod。

### 4.8 用 rqt_graph 看关系

```
rosrun rqt_graph rqt_graph
```

![rqt_graph](../imgs/18-task4-rqtgraph.png)

图上就是 talker 指向 `/chatter`，`/chatter` 再指向 listener，一眼就能看出谁在发谁在收。

节点名后面带了一串数字，像 `/talker_37469_1796608458384`。这是 `anonymous=True` 造成的，它会自动在节点名后面加进程号和时间戳。加了之后就可以同时开好几个同名节点互不冲突。

### 4.9 关于 anonymous=True 的那句话

任务书问：把 listener 里的 `anonymous=True` 删掉，再开第二个 listener，第一个会怎么样？

答案是第一个会被踢下线，直接退出。

原因是 ROS 要求节点名全局唯一。第二个 listener 用同一个名字 `/listener` 去 master 注册的时候，master 会把原来那个同名的先注销掉，第一个 listener 收到关闭指令就结束了。加上 `anonymous=True` 之后两个节点名字不一样，才能一起活着。

---

## 五、Turtlesim 小乌龟

### 5.1 键盘控制

```
终端一：roscore
终端二：rosrun turtlesim turtlesim_node
终端三：rosrun turtlesim turtle_teleop_key
```

![键盘控制](../imgs/19-task5-teleop.png)

左边是仿真窗口，小乌龟已经往前跑了一段留下一条线。右边终端显示 `Reading from keyboard`，还有一行提示 `Use arrow keys to move the turtle. 'q' to quit.`。

方向键对应的是：上箭头往前走，下箭头往后退，左右箭头是转向。

这里有个坑我踩了：`turtle_teleop_key` 只认当前有焦点的窗口。如果焦点跑到别的地方（比如鼠标点了仿真窗口），方向键就完全没反应，终端里还会看到 `^[[A` 这种乱码。解决方法就是用鼠标点一下那个终端，确保它在最前面。

### 5.2 看话题、从终端发指令

先列一下有哪些话题：

```
rostopic list
```

跟这个任务有关的两个：

`/turtle1/cmd_vel` 是接收速度指令的，消息类型 `geometry_msgs/Twist`。

`/turtle1/pose` 是发布乌龟位置和朝向的，消息类型 `turtlesim/Pose`。

再确认一下前者：

```
rostopic info /turtle1/cmd_vel
```

![话题信息](../imgs/20-task5-topicinfo.png)

任务书要求写出来的两项，这里直接答：速度话题的完整名字是 `/turtle1/cmd_vel`，消息类型是 `geometry_msgs/Twist`。

从终端发前进指令：

```
rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist \
'{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

![rostopic pub](../imgs/21-task5-pub.png)

小乌龟就沿直线往前走了。参数解释一下：`-r 2` 是以 2Hz 持续发，不加的话只发一次乌龟几乎不动；`linear.x = 1.0` 是前进速度 1m/s；`angular.z = 0` 表示不转向，所以走直线。

后面那段带花括号的 YAML 一定要用单引号包起来，因为里面有逗号和冒号，不包的话会被 shell 按空格拆成好几个参数，rostopic 就解析错了。

### 5.3 用 Python 画圆

`scripts/draw_circle.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
from geometry_msgs.msg import Twist


def draw_circle():
    rospy.init_node('draw_circle', anonymous=True)

    pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)
    rate = rospy.Rate(10)

    vel = Twist()
    vel.linear.x = 1.0
    vel.linear.y = 0.0
    vel.linear.z = 0.0
    vel.angular.x = 0.0
    vel.angular.y = 0.0
    vel.angular.z = 1.0

    rospy.loginfo("开始画圆: linear.x=%.1f, angular.z=%.1f, 半径=%.1f",
                  vel.linear.x, vel.angular.z, vel.linear.x / vel.angular.z)

    while not rospy.is_shutdown():
        pub.publish(vel)
        rate.sleep()


if __name__ == '__main__':
    try:
        draw_circle()
    except rospy.ROSInterruptException:
        pass
```

跑之前记得把 5.2 那个 `rostopic pub` 先 Ctrl+C 停掉，不然后面两个发布者一起控制同一只乌龟会很乱。

```
rosrun beginner_tutorials draw_circle.py
```

![画圆](../imgs/22-task5-circle.png)

![画圆终端](../imgs/23-task5-circle-term.png)

小乌龟绕了一圈，画出一个完整的圆。

为什么这样能成圆：线速度 `linear.x` 是 1.0，角速度 `angular.z` 是 1.0，两个都不为零，乌龟就一边往前冲一边转，轨迹自然是圆。半径等于线速度除以角速度，所以这里是 1.0 米。想画大圆就把线速度调大，想画小圆就把角速度调大。

---

## 六、踩的坑

### 6.1 ROS 源报 NO_PUBKEY

装到一半 `apt update` 出错了：

```
W: GPG error: http://mirrors.tuna.tsinghua.edu.cn/ros/ubuntu focal InRelease:
   The following signatures couldn't be verified because the public key is
   not available: NO_PUBKEY F42ED6FBAB17C654
E: The repository ... is not signed.
```

然后 `apt install ros-noetic-desktop-full` 直接说找不到这个包。

这里其实是两个问题叠在一起：一个是公钥根本没下载成功（当时 raw.githubusercontent.com 拉不下来），另一个是即使公钥下到 `/usr/share/keyrings/` 了，软件源里没有用 `signed-by` 指过去，apt 照样认为这个源没签名。

我的解决办法是把公钥弄成二进制格式放好，然后在软件源里明确写上用哪个公钥：

```
sudo cp ros-key.gpg /usr/share/keyrings/ros-archive-keyring.gpg

echo "deb [signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
http://mirrors.tuna.tsinghua.edu.cn/ros/ubuntu focal main" \
  | sudo tee /etc/apt/sources.list.d/ros-latest.list

sudo apt update
apt-cache policy ros-noetic-desktop-full
```

`apt-cache policy` 能看到候选版本号之后就正常装了。

所以碰到 NO_PUBKEY，光把公钥文件放对地方还不够，还得让 sources.list 知道去哪找它。

### 6.2 rosrun 说找不到包

```
[rospack] Error: package 'beginner_tutorials' not found
```

包明明在 `~/catkin_ws/src` 下面，但 rosrun 找不到。原因是工作空间的环境没 source 进去，`ROS_PACKAGE_PATH` 里只有 `/opt/ros/noetic/share`，不含自己的 src。

先确认编译产物在不在：

```
ls ~/catkin_ws/devel/setup.bash
echo $ROS_PACKAGE_PATH
```

然后 source 一下就行：

```
source ~/catkin_ws/devel/setup.bash
```

要一劳永逸就写进 bashrc：

```
echo "source ~/catkin_ws/devel/setup.bash" >> ~/.bashrc
```

这个坑很典型，`catkin_make` 成功不代表能用 `rosrun`，还得 source 一次。

### 6.3 环境变量为空

一开始我用 `sudo bash install.sh` 跑的安装脚本，脚本里有 `echo "..." >> ~/.bashrc`，结果开新终端 `ROS_DISTRO` 是空的。

查了一下才明白，`sudo` 跑的时候 `$HOME` 变成 `/root` 了，`~` 自然就展开成 `/root`，所以那行被写进了 `/root/.bashrc`，普通用户根本读不到。

改成写绝对路径就好了：

```
echo "source /opt/ros/noetic/setup.bash" >> /home/ubuntu/.bashrc
source ~/.bashrc
env | grep ROS
```

以后写安装脚本，凡是改用户配置的地方都不能用 `~` 或 `$HOME`。

### 6.4 apt 卡在等待锁

装 xdotool 的时候卡住了，屏幕上一直刷：

```
Waiting for cache lock: Could not get lock /var/lib/dpkg/lock-frontend.
It is held by process 37769 (unattended-upgr)... 131s
```

是 Ubuntu 的自动更新服务 `unattended-upgrades` 在后台装安全更新，占着 dpkg 的锁。

这种情况等它跑完就行，一般几分钟。如果急着装可以先把自动更新停掉：

```
sudo systemctl stop unattended-upgrades
```

千万别去 rm 那个 lock 文件，会把 dpkg 状态搞坏，后面更麻烦。

---

## 七、小结

### 7.1 这周搞清楚的东西

最主要是把 ROS 的通信模型弄明白了。节点之间不是直接调用的，而是通过话题松耦合地传数据：发布者往话题里塞，订阅者从话题里取，两边互相不知道。用 rqt_graph 一看就直观了。

另外三个"必须先做"我也记住了：不先开 roscore，节点连不上 master；不 source `devel/setup.bash`，rosrun 找不到自己的包；不给 py 加执行权限，rosrun 报权限错误。这三条踩过一次就不会再犯。

写四个节点下来，发现 rospy 程序其实都是一个骨架：

```python
import rospy

def main():
    rospy.init_node('名字')
    pub = rospy.Publisher(...)        # 或者 rospy.Subscriber(...)
    while not rospy.is_shutdown():
        ...
```

区别只在于有没有循环、有没有回调。

画圆那个例子让我第一次直观感受到 `v = ωr`。线速度 1、角速度 1，半径就是 1 米，想改圆的大小直接调参数就行，不用改别的。

### 7.2 附加题没做

附加题（多乌龟 launch + rqt_graph + rqt_plot）我没完成。任务书写了不影响 1 到 5 的验收，所以这周先把必做的五个任务跑通、验证稳定了。

主要是时间不够，光 ROS 安装那块 GPG 的问题就折腾了一阵。

不过概念我看懂了。launch 文件就是把"开 roscore + 开几个节点"写进一个 `.launch` 文件，用 `roslaunch` 一次起来。命名空间是给话题和节点加前缀，比如 `sim1/turtle1/cmd_vel` 和 `sim2/turtle1/cmd_vel`，两个 turtlesim 就不会互相干扰。话题重映射是启动时把 `cmd_vel` 指到别的话题上去，不用改代码。

### 7.3 下周打算

补一下附加题。然后把多终端手工启动改成写 launch 文件。再看看 tf 和传感器消息，还有相机相关的 `sensor_msgs/Image` 和 `cv_bridge`，这几个应该是做小车拍照要用到的。

---

## 附录：命令备忘

Linux 这边常用的：

`mkdir -p 路径` 建目录，`touch 文件` 建空文件，`cp` 复制，`mv` 移动或改名，`rm -r` 删目录，`ls -l` 看详情，`grep -rn 关键字 目录` 递归搜内容，`sudo apt install -y 包名` 装软件，`dpkg -l | grep 包名` 查装没装，`ps aux | grep 名字` 找进程，`kill -9 PID` 杀进程。

Python 就两条：`python3 --version` 看版本，`python3 文件名.py` 运行。

ROS 环境：

`source /opt/ros/noetic/setup.bash` 加载系统 ROS，`source ~/catkin_ws/devel/setup.bash` 加载自己的工作空间，`env | grep ROS` 看变量，`rosversion -d` 看发行版。

catkin：`catkin_init_workspace` 在 src 下初始化，`catkin_make` 在 catkin_ws 下编译，`catkin_create_pkg 包名 依赖...` 建包，`rm -rf build devel && catkin_make` 清理重编。

ROS 命令：`roscore` 起核心，`rosnode list` 列节点，`rosnode info /节点` 看详情，`rostopic list` 列话题，`rostopic info /话题` 看话题详情，`rostopic echo /话题` 看内容，`rostopic pub -r 2 /话题 类型 '{...}'` 发消息，`rosrun 包名 脚本.py` 跑自己的节点，`rosrun rqt_graph rqt_graph` 看连接图。

小乌龟：`rosrun turtlesim turtlesim_node` 开仿真窗口，`rosrun turtlesim turtle_teleop_key` 键盘控制。

---

本报告里的命令输出和截图都是实际跑出来的，没有编造。截图全部来自 Ubuntu 20.04.6 虚拟机里的真实终端和窗口。
