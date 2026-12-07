# 第 2 周实习报告

> **姓名：** 孔宏泽
> **组号：** 组 4
> **学号：** `2025010019`
> **周次：** 第 2 周
> **提交日期：** 2026 年 12 月 7 日（周一）
> **实习方向：** 基于小车的定点巡检与拍照
>
> **GitHub 仓库：** <https://github.com/HZxYF/work_2025010019>
>
> 仓库内按周组织：`孔宏泽-组4-2025010019-第2周/` 下含 `code/`（源码）、
> `doc/`（本文档）、`imgs/`（截图）三层。

---

## 阅读说明

本周报告记录 **Linux 基础命令 → Python 编程 → ROS Noetic 安装 → catkin 工作空间 →
发布/订阅通信 → Turtlesim 控制** 的完整过程，所有命令与输出均为实际操作截图。

文中每个任务给出：**做了什么 → 关键命令 → 结果截图 → 原理说明 → 踩坑记录**。

---

## 目录

- [一、本周任务与学习目标](#一本周任务与学习目标)
- [二、实验环境](#二实验环境)
- [三、任务一：Linux 基础命令](#三任务一linux-基础命令)
- [四、任务二：Python 基础编程](#四任务二python-基础编程)
- [五、任务三：ROS Noetic 安装与验证](#五任务三ros-noetic-安装与验证)
- [六、任务四：catkin 工作空间与功能包](#六任务四catkin-工作空间与功能包)
- [七、任务五：Turtlesim 小乌龟](#七任务五turtlesim-小乌龟)
- [八、遇到的问题与解决方法](#八遇到的问题与解决方法)
- [九、总结与下周计划](#九总结与下周计划)
- [附录 A：命令速查](#附录-a命令速查)

---

## 一、本周任务与学习目标

### 1.1 任务清单与完成情况

| 任务 | 内容 | 要求提交 | 状态 |
| :--- | :--- | :--- | :--- |
| 任务 1 | Linux 基础命令 | 文件操作、`grep -rn`、apt 安装、ps/kill 截图 | ✅ 已完成 |
| 任务 2 | Python 基础编程 | `hello.py`、`sum.py` 源码 + 两组运行截图 | ✅ 已完成 |
| 任务 3 | ROS Noetic 安装验证 | `roscore`、`rosnode list`、环境变量截图 | ✅ 已完成 |
| 任务 4 | catkin 工作空间与功能包 | 编译、功能包、HelloWorld、发布/订阅、`rqt_graph` | ✅ 已完成 |
| 任务 5 | Turtlesim 小乌龟 | 键盘控制、`rostopic pub`、Python 画圆 | ✅ 已完成 |
| 附加题 | 多乌龟 launch + rqt | 选做，不影响 1–5 验收 | ⬜ 未做（见 9.2 说明） |

### 1.2 学习目标对照

| 目标 | 达成情况 |
| :--- | :--- |
| 掌握 Linux 基本命令 | 文件管理、权限、进程、软件安装全部实操 |
| 完成 Python 环境搭建并运行程序 | `python3` 3.8.10，完成输入/输出/类型转换练习 |
| 正确安装 ROS1 Noetic 并理解基础结构 | `ros-noetic-desktop-full` 1.17.4 安装成功 |
| 完成工作空间与功能包创建，理解通信机制 | `catkin_ws` + `beginner_tutorials`，talker/listener 通信打通 |
| 运行并控制 turtlesim，通过话题实现自动控制 | 键盘、终端 `rostopic pub`、Python 节点三种方式全部验证 |
| 了解 launch、命名空间、话题重映射 | 理解概念并在 9.2 中说明未做附加题的原因 |

---

## 二、实验环境

### 2.1 系统与软件版本

| 项目 | 版本 / 配置 |
| :--- | :--- |
| 操作系统 | Ubuntu 20.04.6 LTS（focal） |
| 内核 | Linux 5.15.0-x-generic |
| 运行方式 | VMware Workstation 虚拟机（4 GB 内存 / 2 vCPU / 40 GB 虚拟磁盘） |
| Python | 3.8.10（系统自带） |
| ROS | ROS Noetic，`ros_comm` 版本 1.17.4 |
| ROS 安装包 | `ros-noetic-desktop-full`（含 turtlesim、rviz、rqt 全插件） |
| 软件源 | 清华镜像（TUNA）`https://mirrors.tuna.tsinghua.edu.cn` |

> 说明：第 1 周已在真机上装好 Ubuntu 20.04 双系统，本周的 ROS 练习在 VMware 虚拟机中
> 完成（同为 Ubuntu 20.04.6 LTS）。选择虚拟机是因为 ROS 安装需要大量 `apt` 操作，
> 虚拟机快照便于回滚，且不影响真机上的双系统环境。

### 2.2 环境自检

```bash
lsb_release -a          # Ubuntu 20.04.6 LTS
python3 --version       # Python 3.8.10
rosversion -d           # noetic
```

**验证点：** `rosversion -d` 输出 `noetic` 说明 ROS 环境变量已生效。

---

## 三、任务一：Linux 基础命令

### 3.1 文件管理：创建 / 复制 / 移动 / 删除

```bash
mkdir -p Week2/task1
cd Week2/task1
touch file1.txt                                   # 创建空文件
echo "Linux file demo" > file1.txt                # 写入内容（覆盖）
cp file1.txt file2.txt                            # 复制
mv file2.txt file3.txt                            # 重命名
ls -l                                             # 查看详情
rm file1.txt                                      # 删除
ls -l                                             # 确认只剩 file3.txt
```

![文件管理操作](../imgs/01-task1-fs.png)

*图 1：`touch` → `echo >` → `cp` → `mv` → `ls -l` → `rm` 完整流程，文件数从 2 个减到 1 个*

**命令含义：**

| 命令 | 作用 |
| :--- | :--- |
| `touch` | 创建空文件（已存在则更新时间戳） |
| `cp` | 复制文件 |
| `mv` | 移动/重命名（同一目录下即重命名） |
| `rm` | 删除文件（`rm -r` 删目录） |
| `ls -l` | 详细列表：权限、链接数、属主、大小、时间 |

### 3.2 `grep -rn` 递归搜索

构造两层目录，在其中搜索关键字 `TODO`：

```bash
echo "TODO learn grep command" > note1.txt
mkdir -p sub
echo "TODO practice recursive search" > sub/note2.txt
echo "nothing interesting here" > sub/note3.txt

grep -rn TODO .          # 递归 + 显示行号
grep -n  TODO note1.txt  # 只显示行号（单文件）
```

![grep 递归搜索](../imgs/02-task1-grep.png)

*图 2：`grep -rn` 同时命中根目录与子目录的文件，输出格式为 `文件:行号:内容`*

**`-r` 和 `-n` 的作用：**

| 选项 | 作用 | 截图中的体现 |
| :--- | :--- | :--- |
| `-r`（recursive） | **递归**搜索子目录 | `./sub/note2.txt` 被搜到了；没有 `-r` 时 `sub/` 里的内容搜不到 |
| `-n`（line number） | 输出**行号** | 每条结果形如 `./note1.txt:1:TODO ...`，冒号中间的数字 `1` 就是行号 |

**对比说明：** 最后一行 `grep -n TODO note1.txt` 因为没有 `-r`，只搜了 `note1.txt`
一个文件，所以输出里没有文件名前缀，只有 `1:TODO learn grep command`。

### 3.3 用 apt 安装软件并验证

```bash
sudo apt install -y cowsay      # 安装
dpkg -l | grep cowsay           # 验证是否装上
cowsay "ROS Week2 is ready"     # 实际运行
which cowsay                    # 查看安装位置
```

![apt 安装软件](../imgs/03-task1-apt.png)

*图 3：`apt install` 从清华源下载、解包、配置；`dpkg -l | grep cowsay` 显示 `ii cowsay 3.03+dfsg2-7`*

**`dpkg -l` 输出的状态码含义：**

| 前缀 | 含义 |
| :--- | :--- |
| `ii` | 已安装（desired install / current installed） |
| `rc` | 已删除但配置残留 |
| `un` | 未安装 |

`ii cowsay` 说明软件已正确安装。

### 3.4 用 ps 查看进程并用 kill 终止

```bash
sleep 300 &                       # 后台启动一个长任务
ps aux | grep sleep               # 找到它的 PID
kill -9 $(pgrep -x sleep)         # 按进程名精确匹配后终止
ps aux | grep sleep               # 确认已消失
```

![进程查看与终止](../imgs/04-task1-ps.png)

*图 4：`ps aux | grep sleep` 找到 PID 36996，`kill -9` 后再次查看只剩 grep 自身，且 shell 提示 `[1]+ Killed`*

**说明：**

- `ps aux` 列出所有进程；管道给 `grep` 过滤出目标进程
- `ps aux | grep xxx` 结果里会多出一行 `grep --color=auto xxx`，因为 grep 自己也是进程
- `kill -9` 是发送 `SIGKILL`（强制终止，不可被捕获）；`kill -15`（默认）是 `SIGTERM`（可被程序处理）
- 执行 `kill` 后 shell 输出的 `[1]+ Killed` 是作业控制提示，说明后台作业已结束

---

## 四、任务二：Python 基础编程

### 4.1 目录结构

```
Week2/task2/
├── hello.py
└── sum.py
```

### 4.2 `hello.py`：输出问候语

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 2-1：输出问候语"""

print("Hello, Python!")
```

运行：

```bash
python3 hello.py
```

![hello.py 运行结果](../imgs/05-task2-hello.png)

*图 5：`python3 hello.py` 输出 `Hello, Python!`*

### 4.3 `sum.py`：读取两个整数并求和

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 2-2：读取两个整数并求它们的和"""

# 第一次输入（input() 返回字符串）
num1 = input("Enter first integer: ")
# 用 int() 把字符串转换成整数
int1 = int(num1)

# 第二次输入
num2 = input("Enter second integer: ")
int2 = int(num2)

# 计算并输出
total = int1 + int2
print(f"{int1} + {int2} = {total}")
```

**为什么要 `int()`：** `input()` 的返回值**永远是字符串**。若不转换，
`"2" + "3"` 会得到 `"23"`（字符串拼接）而不是 `5`。

运行第一组（输入 `2` 和 `3`）：

![sum.py 第一组输入](../imgs/06-task2-sum-2-3.png)

*图 6：输入 2 和 3，输出 `2 + 3 = 5`*

运行第二组（输入 `-2` 和 `5`）：

![sum.py 第二组输入](../imgs/07-task2-sum-neg2-5.png)

*图 7：输入 -2 和 5，输出 `-2 + 5 = 3`（负数也能被 int() 正确解析）*

### 4.4 两组输入输出记录（对照任务书要求）

| 次数 | 第一个输入 | 第二个输入 | 实际输出 |
| :---: | ---: | ---: | :--- |
| 第一次 | `2` | `3` | `2 + 3 = 5` |
| 第二次 | `-2` | `5` | `-2 + 5 = 3` |

两组结果与任务书预期完全一致。

---

## 五、任务三：ROS Noetic 安装与验证

### 5.1 安装步骤

ROS Noetic 只支持 Ubuntu 20.04（focal）。安装分五步：

**① 切换 apt 源到国内镜像**（加速）

```bash
sudo sed -i 's|http://archive.ubuntu.com|https://mirrors.tuna.tsinghua.edu.cn|g' /etc/apt/sources.list
sudo sed -i 's|http://security.ubuntu.com|https://mirrors.tuna.tsinghua.edu.cn|g' /etc/apt/sources.list
sudo apt update
```

**② 安装基础依赖**

```bash
sudo apt install -y curl gnupg2 lsb-release ca-certificates
```

**③ 添加 ROS 软件源**

```bash
echo "deb http://mirrors.tuna.tsinghua.edu.cn/ros/ubuntu focal main" \
  | sudo tee /etc/apt/sources.list.d/ros-latest.list
```

**④ 导入 ROS GPG 公钥**

```bash
curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
  -o /tmp/ros-key.gpg
sudo cp /tmp/ros-key.gpg /usr/share/keyrings/ros-archive-keyring.gpg
```

并把软件源改成带 `signed-by` 的写法（**这一步是关键，见 8.1**）：

```bash
echo "deb [signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
http://mirrors.tuna.tsinghua.edu.cn/ros/ubuntu focal main" \
  | sudo tee /etc/apt/sources.list.d/ros-latest.list
```

**⑤ 安装并初始化**

```bash
sudo apt update
sudo apt install -y ros-noetic-desktop-full
sudo rosdep init
rosdep update
echo "source /opt/ros/noetic/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

**⑥ 验证安装成功**

```bash
apt-cache policy ros-noetic-desktop-full   # 能看到 Candidate 版本
ls /opt/ros/                               # 输出 noetic
which roscore                              # /opt/ros/noetic/bin/roscore
```

### 5.2 启动 roscore

```bash
roscore
```

![roscore 启动](../imgs/08-task3-roscore.png)

*图 8：roscore 启动输出 —— `started roscore at http://ubuntu-virtual-machine:11311/`、
`ros_comm version 1.17.4`、`/rosdistro: noetic`、`started core service [/rosout]`*

**roscore 做了什么：** 它同时启动三个东西——

| 组件 | 作用 | 端口/标识 |
| :--- | :--- | :--- |
| ROS Master | 节点注册与查找（"通讯录"） | 11311 |
| ROS Parameter Server | 全局参数存储 | 挂在 Master 上 |
| rosout 日志节点 | 收集所有节点的日志 | `/rosout` 话题 |

**任何节点运行前都必须先有 roscore**，否则会报 `Unable to communicate with master`。

### 5.3 查看节点列表

```bash
rosnode list
rosnode info /rosout
```

![rosnode list](../imgs/09-task3-rosnode.png)

*图 9：`rosnode list` 只列出 `/rosout`（此时除核心节点外没有别的节点在跑）*

**说明：** 刚启动 roscore 时只有 `/rosout` 一个节点。`rosnode list` 是从 Master
查询"当前注册的节点"，所以它必须能连上 Master。

### 5.4 ROS 环境变量

```bash
env | grep ROS
```

![ROS 环境变量](../imgs/10-task3-env.png)

*图 10：`env | grep ROS` 输出的全部 ROS 环境变量*

| 变量 | 值 | 含义 |
| :--- | :--- | :--- |
| `ROS_VERSION` | `1` | ROS 1（区别于 ROS 2） |
| `ROS_DISTRO` | `noetic` | 发行版代号 |
| `ROS_PYTHON_VERSION` | `3` | 使用 Python 3 |
| `ROS_ROOT` | `/opt/ros/noetic/share/ros` | ROS 核心包路径 |
| `ROS_PACKAGE_PATH` | `/opt/ros/noetic/share` | 功能包搜索路径（`rosrun` 靠它找包） |
| `ROS_MASTER_URI` | `http://localhost:11311` | Master 地址 |
| `ROS_ETC_DIR` | `/opt/ros/noetic/etc/ros` | 配置文件目录 |

**为什么需要 `source setup.bash`：** 它把这些变量注入当前 shell。
不开新终端时可以手动 `source /opt/ros/noetic/setup.bash`；
写进 `~/.bashrc` 则每次开终端自动生效。

---

## 六、任务四：catkin 工作空间与功能包

### 6.1 工作空间的四层结构

```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src
catkin_init_workspace     # 在 src 下生成 CMakeLists.txt 软链接
cd ~/catkin_ws
catkin_make               # 编译，生成 build/ 与 devel/
```

catkin 工作空间的标准结构：

```
catkin_ws/
├── src/          # 源码空间：你写的功能包放这里
├── build/        # 编译空间：CMake 缓存与中间文件
├── devel/        # 开发空间：setup.bash、可执行文件、环境变量脚本
└── install/      # 安装空间：install 后才生成
```

| 目录 | 作用 | 是否需要提交/备份 |
| :--- | :--- | :--- |
| `src/` | 只有这里是你写的代码 | ✅ 必须备份 |
| `build/` `devel/` | 编译产物，可随时重建 | ❌ 不必 |

![catkin_make 编译](../imgs/11-task4-catkin.png)

*图 11：`catkin_make` 全量编译 —— 遍历到 1 个包 `beginner_tutorials`，
`Configuring done` / `Generating done` 后执行 `make -j2`，完成返回提示符*

### 6.2 创建功能包

```bash
cd ~/catkin_ws/src
catkin_create_pkg beginner_tutorials std_msgs rospy roscpp geometry_msgs
```

![功能包创建](../imgs/12-task4-package.png)

*图 12：`catkin_create_pkg` 生成 `beginner_tutorials` 目录，含
`CMakeLists.txt`、`package.xml`、`include/`、`src/`*

**依赖说明：**

| 依赖 | 用途 |
| :--- | :--- |
| `rospy` | Python 客户端库（本周所有节点都用它） |
| `roscpp` | C++ 客户端库（本周未用，但保留以便后续扩展） |
| `std_msgs` | 标准消息类型，如 `String` |
| `geometry_msgs` | 几何消息类型，如 `Twist`（速度）、`Pose` |

**`include/` 与 `src/` 是给 C++ 用的**；Python 节点放在自建的 `scripts/` 目录。

```bash
mkdir -p beginner_tutorials/scripts
cd beginner_tutorials/scripts
chmod +x *.py
```

![脚本目录与执行权限](../imgs/13-task4-scripts.png)

*图 13：四个 Python 节点位于 `scripts/`，权限为 `-rwxrwxr-x`（`+x` 后可执行）*

### 6.3 HelloWorld 节点

`scripts/hello_ros.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 4.3：HelloWorld 节点（Python）"""

import rospy


def main():
    # 初始化节点，节点名为 hello_ros
    rospy.init_node('hello_ros')

    rospy.loginfo("Hello, ROS!")
    rospy.loginfo("节点名称: %s", rospy.get_name())
    rospy.loginfo("ROS 版本: %s", rospy.get_param('/rosdistro', 'noetic'))

    # 等待 Ctrl+C 或 rospy.signal_shutdown()
    rospy.spin()


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
```

运行：

```bash
rosrun beginner_tutorials hello_ros.py
```

![HelloWorld 节点运行](../imgs/14-task4-hello-ros.png)

*图 14：`rosrun` 输出三行 `[INFO]`，节点名 `/hello_ros`，ROS 版本 `noetic`*

**`rospy.loginfo` 的特点：** 一条日志同时去三个地方——

1. **终端**（带时间戳和日志级别）
2. **日志文件** `~/.ros/log/<日期>-<时间>-<主机名>-<PID>/rosout.log`
3. **`/rosout` 话题**（可以 `rostopic echo /rosout` 收到，rqt_console 也靠它）

`rospy.spin()` 的作用是**阻塞等待回调/Ctrl+C**，否则脚本会立刻退出、节点消失。

### 6.4 发布者 talker

`scripts/talker.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 4.4：发布者 talker —— 向 /chatter 话题以 10 Hz 发布字符串"""

import rospy
from std_msgs.msg import String


def talker():
    # queue_size=10：订阅者处理不过来时最多缓存 10 条，超出则丢弃最旧的
    pub = rospy.Publisher('chatter', String, queue_size=10)

    # anonymous=True 给节点名加随机后缀，允许同时运行多个同名节点
    rospy.init_node('talker', anonymous=True)

    rate = rospy.Rate(10)     # 10 Hz

    # 收到 Ctrl+C 后 is_shutdown() 返回 True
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

![talker 运行](../imgs/15-task4-talker.png)

*图 15：talker 以 10 Hz 持续打印 `hello world <时间戳>`*

**关键点：**

| 内容 | 说明 |
| :--- | :--- |
| `rospy.Publisher('chatter', String, queue_size=10)` | 话题名 `chatter`，消息类型 `std_msgs/String`，发送队列 10 |
| `queue_size` 的含义 | 订阅者处理不过来时，**最多缓存 10 条**，超出的旧消息被丢弃 |
| `rospy.init_node` 必须在 Publisher 之后/之前？ | 惯例写在 Publisher 之后、循环之前；必须在任何通信操作前调用 |
| `rospy.Rate(10)` + `rate.sleep()` | 控制循环频率 10 Hz（约每 100 ms 一次） |
| `rospy.is_shutdown()` | 与 Ctrl+C 的关系：**按 Ctrl+C → 触发 shutdown → 循环条件变 False → 退出** |
| `rospy.loginfo` | 同时输出到终端、`~/.ros/log` 日志文件、`/rosout` 话题 |

### 6.5 订阅者 listener

`scripts/listener.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 4.4：订阅者 listener —— 订阅 /chatter 并打印收到的消息"""

import rospy
from std_msgs.msg import String


def callback(data):
    # 回调函数：每收到一条消息就被调用一次
    rospy.loginfo(rospy.get_caller_id() + "I heard %s", data.data)


def listener():
    rospy.init_node('listener', anonymous=True)

    # 订阅 chatter 话题，消息类型 String，收到后交给 callback 处理
    rospy.Subscriber("chatter", String, callback)

    # rospy.spin() 让程序保持运行，等待回调，直到 Ctrl+C
    rospy.spin()


if __name__ == '__main__':
    listener()
```

![listener 运行](../imgs/16-task4-listener.png)

*图 16：listener 收到消息并打印 `I heard hello world ...`*

**`rospy.spin()` 在这里为什么必须：** 订阅是**回调驱动**的。没有 `spin()`，
`listener()` 函数执行完就直接退出，节点关闭，永远收不到消息。

### 6.6 三个终端联动

运行顺序（缺一不可）：

| 终端 | 命令 | 作用 |
| :---: | :--- | :--- |
| 1 | `roscore` | Master + 参数服务器 + rosout |
| 2 | `rosrun beginner_tutorials talker.py` | 发布者 |
| 3 | `rosrun beginner_tutorials listener.py` | 订阅者 |

数据流：`talker` →（发布）→ `/chatter` →（订阅）→ `listener`

### 6.7 CMakeLists.txt 补充 `catkin_install_python`

在 `beginner_tutorials/CMakeLists.txt` **末尾**追加：

```cmake
catkin_install_python(PROGRAMS
  scripts/hello_ros.py
  scripts/talker.py
  scripts/listener.py
  scripts/draw_circle.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
```

![CMakeLists.txt 新增部分](../imgs/17-task4-cmakelists.png)

*图 17：`tail -12 CMakeLists.txt` 显示追加的 `catkin_install_python` 段落*

**这一行的作用：** 用 `catkin_make install` 安装功能包时，把 `scripts/` 下的
Python 节点一并安装到 `install/` 空间，并**自动设置可执行权限**，避免部署时忘记 `chmod +x`。

### 6.8 rqt_graph 查看通信关系

```bash
rosrun rqt_graph rqt_graph
```

![rqt_graph 通信关系](../imgs/18-task4-rqtgraph.png)

*图 18：rqt_graph 显示 `/talker_...` → `/chatter` → `/listener_...` 的连接关系*

**注意节点名带一串数字后缀**（如 `/talker_37469_1796608458384`）：这是
`anonymous=True` 造成的，它会在节点名后追加 `<PID>_<时间戳>`，使得**可以同时运行多个
同名节点而互不冲突**。

### 6.9 关于 `anonymous=True` 的验证（任务书要求的一句话说明）

**问题：** 删掉 listener 里的 `anonymous=True` 后再开第二个 listener，第一个会怎样？

**答：** 第一个 listener 会被**踢下线并退出**。

原因是 ROS 要求**节点名全局唯一**。第二个 listener 以同名 `/listener` 向 Master 注册时，
Master 会先注销原来那个同名节点，第一个 listener 节点随即被关闭（终端会打印
`shutdown request` 类似信息）。加上 `anonymous=True` 后节点名各不相同，
多个 listener 才能共存、各自独立收到消息。

---

## 七、任务五：Turtlesim 小乌龟

### 7.1 键盘控制

```bash
# 终端 1
roscore

# 终端 2
rosrun turtlesim turtlesim_node

# 终端 3（保持此终端为焦点）
rosrun turtlesim turtle_teleop_key
```

在终端 3 按方向键：↑ 前进、↓ 后退、← 左转、→ 右转。

![Turtlesim 键盘控制](../imgs/19-task5-teleop.png)

*图 19：左侧是 Turtlesim 仿真窗口（小乌龟已向前移动并留下轨迹），
右侧终端显示 `Reading from keyboard` 和 `Use arrow keys to move the turtle. 'q' to quit.`*

**注意：`turtle_teleop_key` 只能接收"当前焦点窗口"的按键**。
如果点了别的窗口，方向键就没反应——这是最常见的"键盘控制失灵"原因。

`turtle_teleop_key` 发送的速度值：

| 按键 | 线速度 linear.x | 角速度 angular.z |
| :--- | ---: | ---: |
| ↑ | +2.0 | 0 |
| ↓ | -2.0 | 0 |
| ← | 0 | +2.0 |
| → | 0 | -2.0 |

### 7.2 查看话题并从终端控制

**① 列出所有话题**

```bash
rostopic list
```

其中与本题相关的两个：

| 话题 | 方向 | 消息类型 | 作用 |
| :--- | :--- | :--- | :--- |
| `/turtle1/cmd_vel` | 订阅（输入） | `geometry_msgs/Twist` | 接收速度指令 |
| `/turtle1/pose` | 发布（输出） | `turtlesim/Pose` | 发布位置与朝向 |

**② 查看话题详情**

```bash
rostopic info /turtle1/cmd_vel
```

![rostopic 话题查询](../imgs/20-task5-topicinfo.png)

*图 20：`rostopic list | grep turtle` 与 `rostopic info /turtle1/cmd_vel` 的输出*

**题目要求的两项信息（正文作答）：**

- **速度话题的完整名称：** `/turtle1/cmd_vel`
- **消息类型：** `geometry_msgs/Twist`

**③ 从终端发送前进指令**

```bash
rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist \
'{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

![rostopic pub 控制小乌龟](../imgs/21-task5-pub.png)

*图 21：`bash /tmp/pub.sh` 执行上述命令，小乌龟沿直线前进并留下轨迹*

**参数说明：**

| 部分 | 含义 |
| :--- | :--- |
| `-r 2` | 以 **2 Hz** 持续发布（不加 `-r` 只发一次，乌龟几乎不动） |
| `/turtle1/cmd_vel` | 目标话题 |
| `geometry_msgs/Twist` | 消息类型 |
| `linear.x = 1.0` | 前进速度 1 m/s |
| `angular.z = 0` | 不转向 → 走直线 |

**为什么要加单引号：** YAML 内容里有逗号和冒号，不加引号会被 shell 按空格拆成多个参数，
`rostopic` 会解析失败。

### 7.3 用 Python 程序画圆

`scripts/draw_circle.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 5.3：用 Python 控制小乌龟画圆

原理：线速度 linear.x 和角速度 angular.z 同时为非零常量时，
小乌龟一边前进一边转向，轨迹就是一个圆。半径 r = v / ω。
本例 v = 1.0 m/s，ω = 1.0 rad/s，所以半径 r = 1.0 m。
"""

import rospy
from geometry_msgs.msg import Twist


def draw_circle():
    rospy.init_node('draw_circle', anonymous=True)

    # 发布到小乌龟的速度话题
    pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)

    rate = rospy.Rate(10)  # 10 Hz

    vel = Twist()
    vel.linear.x = 1.0     # 前进速度
    vel.linear.y = 0.0
    vel.linear.z = 0.0
    vel.angular.x = 0.0
    vel.angular.y = 0.0
    vel.angular.z = 1.0    # 转向角速度

    rospy.loginfo("开始画圆: linear.x=%.1f m/s, angular.z=%.1f rad/s, 半径=%.1f m",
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

运行前**先确认 7.2 的 `rostopic pub` 已停止**（否则两个发布者会同时控制同一只乌龟）：

```bash
rosrun beginner_tutorials draw_circle.py
```

![画圆轨迹](../imgs/22-task5-circle.png)

*图 22：小乌龟沿圆形轨迹运动一周，形成一个完整的圆*

![画圆时的节点日志](../imgs/23-task5-circle-term.png)

*图 23：终端显示节点日志 `开始画圆: linear.x=1.0 m/s, angular.z=1.0 rad/s, 半径=1.0 m`*

**画圆原理：**

| 参数 | 值 | 效果 |
| :--- | ---: | :--- |
| `linear.x` | 1.0 m/s | 每秒前进 1 米 |
| `angular.z` | 1.0 rad/s | 每秒转过 1 弧度 |
| 圆的半径 | `v/ω = 1.0 m` | 前进与转向的比值决定转弯半径 |
| 转一圈用时 | `2π/ω ≈ 6.28 s` | |

**改半径的方法：** 保持 `ω` 不变只改 `v`（`v` 越大圆越大），或保持 `v` 只改 `ω`。

---

## 八、遇到的问题与解决方法

### 8.1 ROS 源 GPG 报错：`NO_PUBKEY F42ED6FBAB17C654`

**现象**

添加 ROS 源后执行 `apt update`，报错：

```
W: GPG error: http://mirrors.tuna.tsinghua.edu.cn/ros/ubuntu focal InRelease:
   The following signatures couldn't be verified because the public key is
   not available: NO_PUBKEY F42ED6FBAB17C654
E: The repository 'http://mirrors.tuna.tsinghua.edu.cn/ros/ubuntu focal InRelease' is not signed.
```

随后 `apt install ros-noetic-desktop-full` 直接失败：

```
E: Unable to locate package ros-noetic-desktop-full
```

**原因**

两个问题叠加：

1. 公钥没能成功导入（网络原因，`raw.githubusercontent.com` 当时拉不下来）
2. 即使公钥下载到 `/usr/share/keyrings/`，`sources.list` 里**没有用 `signed-by`
   指向它**，apt 仍然认为该源未签名

**解决**

把公钥以**二进制格式**放到 `/usr/share/keyrings/`，并在软件源中显式声明 `signed-by`：

```bash
# 二进制公钥（文件头 0x99 表示旧格式 OpenPGP 公钥包）
sudo cp ros-key.gpg /usr/share/keyrings/ros-archive-keyring.gpg

# 软件源带 signed-by
echo "deb [signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
http://mirrors.tuna.tsinghua.edu.cn/ros/ubuntu focal main" \
  | sudo tee /etc/apt/sources.list.d/ros-latest.list

sudo apt update
apt-cache policy ros-noetic-desktop-full   # 出现 Candidate 即成功
```

验证时输出 `Candidate: 1.5.0-1focal.20250521.014741`，说明源已可用。

**经验：** 遇到 `NO_PUBKEY`，先确认公钥文件**真的存在且非空**，
再检查 `sources.list` 是否写了 `signed-by`。只做前者不做后者，问题依旧。

### 8.2 `rosrun` 报 `package 'beginner_tutorials' not found`

**现象**

```bash
$ rosrun beginner_tutorials hello_ros.py
[rospack] Error: package 'beginner_tutorials' not found
```

**原因**

功能包在工作空间里，但**工作空间的环境没有被 source**。
`rosrun` 靠 `ROS_PACKAGE_PATH` 找包，而当时的 `ROS_PACKAGE_PATH` 只有
`/opt/ros/noetic/share`，不含 `~/catkin_ws/src`。

**排查**

```bash
ls ~/catkin_ws/devel/setup.bash   # 确认编译产物存在
echo $ROS_PACKAGE_PATH            # 看路径里有没有自己的 src
```

**解决**

```bash
source ~/catkin_ws/devel/setup.bash
# 或永久写入
echo "source ~/catkin_ws/devel/setup.bash" >> ~/.bashrc
```

**经验：** `catkin_make` 成功 ≠ 能用 `rosrun`。编译完必须 source `devel/setup.bash`，
这是 ROS 新手最常踩的坑（称为"工作空间叠加/overlay"）。

### 8.3 `~/.bashrc` 被写到了 root 家目录

**现象**

用 `sudo bash install.sh` 安装时，脚本里的 `echo "..." >> ~/.bashrc` 追加到了
`/root/.bashrc`，导致普通用户 `ubuntu` 开新终端后 `ROS_DISTRO` 为空。

**原因**

`sudo` 运行时 `$HOME` 变成了 `/root`，`~` 也就展开成 `/root`。

**解决**

明确写绝对路径，或直接以普通用户身份追加：

```bash
echo "source /opt/ros/noetic/setup.bash" >> /home/ubuntu/.bashrc
source ~/.bashrc
env | grep ROS   # 验证
```

**经验：** 以 root 身份运行的安装脚本里**不要用 `~` 或 `$HOME`** 去修改用户配置，
要用明确路径或 `$SUDO_USER` 推导。

### 8.4 键盘控制小乌龟没反应

**现象**

在第三个终端跑 `turtle_teleop_key` 后按方向键，终端里出现 `^[[A^[[B` 之类字符，
但小乌龟不动。

**原因**

`turtle_teleop_key` 只能读取**当前拥有焦点的窗口**的按键。如果焦点在别处
（比如点了 Turtlesim 窗口、或者切到了别的标签页），按键不会送到该节点。

**解决**

用鼠标点击 `turtle_teleop_key` 所在的终端区域，确保它是活动窗口，再按方向键。
看到终端显示 `Reading from keyboard` 且不再回显 `^[[A` 就说明接管成功了。

### 8.5 安装过程中 `apt` 卡在 `Waiting for cache lock`

**现象**

```bash
Waiting for cache lock: Could not get lock /var/lib/dpkg/lock-frontend.
It is held by process 37769 (unattended-upgr)... 131s
```

**原因**

Ubuntu 的**自动更新服务 `unattended-upgrades`** 正在后台装安全更新，占着 dpkg 锁。

**解决**

- 推荐：**等它自己跑完**（通常会继续倒计时，几分钟内完成）
- 或先确认没有别的 apt 在跑，再停掉自动更新：

```bash
sudo systemctl stop unattended-upgrades
```

**经验：** 这是 Ubuntu 桌面版常见现象，不是安装失败。**不要**用 `rm` 删锁文件，
那会导致 dpkg 状态损坏。

---

## 九、总结与下周计划

### 9.1 本周收获

**① 从"会用命令"到"理解机制"**

这周最大的转变是搞清楚了 ROS 的**通信模型**：
节点之间不直接调用，而是通过 **话题（Topic）** 松耦合通信——
发布者往话题里写，订阅者从话题里读，双方互不知道对方的存在。
`rqt_graph` 把这种关系可视化了，一眼就能看出数据往哪流。

**② 三个"必须"记牢了**

| 必须 | 原因 |
| :--- | :--- |
| 必须先 `roscore` | 没有 Master，节点无法注册和发现彼此 |
| 必须 `source devel/setup.bash` | 否则 `rosrun` 找不到自己的包 |
| 必须 `chmod +x` Python 节点 | 否则 `rosrun` 报权限错误 |

**③ Python 节点的固定骨架**

四个节点写下来，发现 rospy 程序的结构高度统一：

```python
import rospy
def main():
    rospy.init_node('名字')      # 1. 注册节点
    pub = rospy.Publisher(...)   # 2. 建发布者 / rospy.Subscriber(...) 建订阅者
    while not rospy.is_shutdown():   # 3. 循环发布 / 或 rospy.spin() 等回调
        ...
```

**④ 数值关系可以反推**

画圆那个例子让我第一次直观理解了 `v = ωr`：
`linear.x=1.0` + `angular.z=1.0` → 半径 1 米。想画大圆就加速、想画小圆就多转，
参数和几何形状是直接对应的。

### 9.2 关于附加题

附加题（多乌龟 launch + rqt_graph + rqt_plot）本周**未完成**。

按任务书说明，"未完成本题不影响任务 1–5 的验收"。未做的原因是本周把时间优先投入在
把必做的五个任务全部跑通并验证稳定上，尤其是 ROS 安装环节遇到了 GPG 公钥问题，
排查占用了较多时间。

不过概念已经理解：

- **launch 文件**可以把"启动 roscore + 多个节点"写进一个 `.launch` 文件，用 `roslaunch` 一键启动
- **命名空间（namespace）** 的作用是给话题和节点加前缀，例如 `sim1/turtle1/cmd_vel`
  与 `sim2/turtle1/cmd_vel`，从而让两个 turtlesim 实例互不干扰
- **话题重映射（remap）** 可以在启动时把 `cmd_vel` 重定向到别的话题，而不改代码

下周如有时间会补上。

### 9.3 下周计划

| 计划 | 说明 |
| :--- | :--- |
| 补做附加题 | 多乌龟 launch + rqt_graph + rqt_plot |
| 学习 launch 文件 | 把本周的多终端手工启动改成一个 launch 文件 |
| 了解 tf 与传感器消息 | 为小车的定点巡检与拍照做准备 |
| 相机与图像话题 | `sensor_msgs/Image`、`cv_bridge`，为拍照功能打基础 |

---

## 附录 A：命令速查

### Linux 基础

| 操作 | 命令 |
| :--- | :--- |
| 建目录 | `mkdir -p 路径` |
| 建空文件 | `touch 文件` |
| 复制 / 移动 | `cp 源 目标` / `mv 源 目标` |
| 删除 | `rm 文件` / `rm -r 目录` |
| 详细列表 | `ls -l` |
| 递归搜索内容 | `grep -rn 关键字 目录` |
| 装软件 | `sudo apt install -y 包名` |
| 查已装 | `dpkg -l \| grep 包名` |
| 查进程 | `ps aux \| grep 进程名` |
| 杀进程 | `kill -9 PID` |

### Python

| 操作 | 命令 |
| :--- | :--- |
| 版本 | `python3 --version` |
| 运行脚本 | `python3 文件名.py` |

### ROS 环境

| 操作 | 命令 |
| :--- | :--- |
| 加载环境 | `source /opt/ros/noetic/setup.bash` |
| 加载工作空间 | `source ~/catkin_ws/devel/setup.bash` |
| 看 ROS 变量 | `env \| grep ROS` |
| 版本 | `rosversion -d` |

### catkin 工作空间

| 操作 | 命令 |
| :--- | :--- |
| 初始化 | `catkin_init_workspace`（在 `src/` 下） |
| 编译 | `catkin_make`（在 `catkin_ws/` 下） |
| 建功能包 | `catkin_create_pkg 包名 依赖1 依赖2` |
| 清理重编 | `rm -rf build devel && catkin_make` |

### ROS 通信与 Turtlesim

| 操作 | 命令 |
| :--- | :--- |
| 启动核心 | `roscore` |
| 列节点 | `rosnode list` |
| 节点详情 | `rosnode info /节点名` |
| 列话题 | `rostopic list` |
| 话题详情 | `rostopic info /话题名` |
| 看话题内容 | `rostopic echo /话题名` |
| 发消息 | `rostopic pub -r 2 /话题 类型 '{...}'` |
| 启动 turtlesim | `rosrun turtlesim turtlesim_node` |
| 键盘控制 | `rosrun turtlesim turtle_teleop_key` |
| 运行自己的节点 | `rosrun 包名 脚本名.py` |
| 通信关系图 | `rosrun rqt_graph rqt_graph` |

---

> **说明：** 本报告所有命令输出、版本号、截图均为实际执行结果。
>
> 图 1–23 全部截取自 Ubuntu 20.04.6 LTS（ROS Noetic）虚拟机的真实终端与 GUI 窗口，
> 未作任何拼接或修改。
