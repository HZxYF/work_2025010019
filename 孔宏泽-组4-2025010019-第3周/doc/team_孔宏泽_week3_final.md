# 第 3 周实习报告

姓名：孔宏泽　　组号：组 4　　学号：2025010019　　周次：第 3 周

提交日期：2026 年 12 月 14 日

实习方向：基于小车的定点巡检与拍照

GitHub 仓库：<https://github.com/HZxYF/work_2025010019>

本周目录：`srv/` 放服务定义，`scripts/` 放 Python 节点，`urdf/` 放车模，
`worlds/` 放场景，`launch/` 放启动文件，`bags/` 放录制的数据包，
`images/` 放截图，`frames.pdf` 在根目录。

---

## 这周做了什么

这周的任务从"跑通 ROS"进到"用 ROS 搭东西"：

1. 定义一个求和服务，写服务端和客户端
2. 用 TF 搭一棵车体加传感器的三维坐标树
3. 在 RViz 里换参考系对比车体和相机
4. 搭一个四轮仿真车，用键盘开它，录包再回放

环境还是上周那套：Ubuntu 20.04.6 LTS + ROS Noetic，跑在 VMware 虚拟机里。
工作空间是 `~/catkin_ws`，功能包 `beginner_tutorials` 沿用上周的。

开工前按任务书检查了工具，缺两个，用 apt 补上：

```
sudo apt install -y ros-noetic-tf2-tools ros-noetic-teleop-twist-keyboard
rospack find tf2_tools
rospack find teleop_twist_keyboard
```

`dot`（graphviz）、`rviz`、`gazebo_ros`、`gazebo_plugins`、`xacro` 本来就是齐的。

---

## 任务一：写一个求和服务

### 1.1 定义服务接口

在功能包里新建 `srv/AddTwoInts.srv`：

```
int64 a
int64 b
---
int64 sum
```

`---` 上面是请求，下面是响应。两个字段类型都是 `int64`。

要让 catkin 生成 Python 能 import 的服务类型，得改两处配置。

`package.xml` 里加依赖：

```xml
<build_depend>message_generation</build_depend>
<exec_depend>message_runtime</exec_depend>
```

`CMakeLists.txt` 里加三件事：`find_package` 带上 `message_generation`，
用 `add_service_files` 声明 srv 文件，用 `generate_messages` 生成代码，
最后 `catkin_package` 里带上 `message_runtime`：

```cmake
find_package(catkin REQUIRED COMPONENTS
  rospy roscpp std_msgs geometry_msgs turtlesim message_generation
)

add_service_files(
  FILES
  AddTwoInts.srv
)

generate_messages(
  DEPENDENCIES
  std_msgs
)

catkin_package(
  CATKIN_DEPENDS rospy roscpp std_msgs geometry_msgs turtlesim message_runtime
)
```

这里我一开始写成了 `add_message_files`，编译直接报错，说找不到 `msg/` 目录。
后来才反应过来，`.srv` 文件要用 `add_service_files`，`.msg` 才用 `add_message_files`，
两个宏是分开的。

编译完成后验证一下服务类型确实生成了：

```
catkin_make
source ~/catkin_ws/devel/setup.bash
python3 -c "from beginner_tutorials.srv import AddTwoInts; print(AddTwoInts._request_class._slot_types)"
```

输出 `['int64', 'int64']` 就说明请求字段生成对了，响应字段是 `['int64']`。

### 1.2 服务端

`scripts/add_two_ints_server.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse


def handle_add_two_ints(req):
    result = req.a + req.b
    rospy.loginfo("收到请求: a=%d, b=%d -> 计算得 sum=%d", req.a, req.b, result)
    return AddTwoIntsResponse(result)


def main():
    rospy.init_node('add_two_ints_server')
    rospy.Service('add_two_ints', AddTwoInts, handle_add_two_ints)
    rospy.loginfo("服务已就绪，等待客户端请求: /add_two_ints")
    rospy.spin()


if __name__ == '__main__':
    main()
```

`rospy.Service` 把服务名 `add_two_ints`、服务类型 `AddTwoInts` 和回调函数绑在一起。
每来一次请求就调一次 `handle_add_two_ints`，函数返回的 `AddTwoIntsResponse` 就是响应。
最后的 `rospy.spin()` 让节点常驻，能一直处理请求。

### 1.3 客户端

`scripts/add_two_ints_client.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import rospy
from beginner_tutorials.srv import AddTwoInts


def add_two_ints_client(x, y):
    rospy.wait_for_service('add_two_ints', timeout=30)
    try:
        proxy = rospy.ServiceProxy('add_two_ints', AddTwoInts)
        rospy.loginfo("已连接服务，发送请求: a=%d, b=%d", x, y)
        resp = proxy(x, y)
        return resp.sum
    except rospy.ServiceException as e:
        rospy.logerr("服务调用失败: %s", e)
        return None


if __name__ == '__main__':
    if len(sys.argv) == 3:
        a, b = int(sys.argv[1]), int(sys.argv[2])
        rospy.init_node('add_two_ints_client', anonymous=True)
        total = add_two_ints_client(a, b)
        if total is not None:
            rospy.loginfo("收到服务端返回: %d + %d = %d", a, b, total)
    else:
        print("用法: add_two_ints_client.py X Y")
```

`rospy.wait_for_service` 会先等服务员上线，不然客户端比服务端先起会直接报错连不上。
`ServiceProxy` 拿到代理后像调本地函数一样调 `proxy(x, y)`，底层走的是请求-响应。

### 1.4 看一下服务本身

服务起来之后，可以这样查它的接口：

```
rossrv show beginner_tutorials/AddTwoInts
rosservice list
rosservice type /add_two_ints
```

![服务接口](../images/01-service-interface.png)

*图 1：`rossrv show` 看到请求 a、b 和响应 sum；`rosservice list` 里能看到 /add_two_ints，类型是 beginner_tutorials/AddTwoInts*

**服务名和服务类型是两回事**：服务名是 `/add_two_ints`（可以随便改），
服务类型是 `beginner_tutorials/AddTwoInts`（由 .srv 文件决定，客户端必须用同一个）。

### 1.5 运行结果

三个终端：一个 `roscore`，一个服务端，一个客户端。

先跑客户端 `3 5`，再跑一次 `10 20`：

![客户端](../images/03-service-client.png)

*图 2：客户端发了两次请求，分别收到 8 和 30*

服务端这边同时打印了两次收到的请求：

![服务端](../images/02-service-server.png)

*图 3：服务端打印"收到请求: a=3, b=5 -> 计算得 sum=8"和"a=10, b=20 -> sum=30"*

**请求由谁发出、结果由谁计算并返回**：请求由客户端（`add_two_ints_client.py`）
通过 `/add_two_ints` 服务发出，里面带着 a 和 b 两个整数；服务端（`add_two_ints_server.py`）
收到后在 `handle_add_two_ints` 里做加法，把结果打包成 `AddTwoIntsResponse` 返回；
客户端拿到响应后打印出来。整个过程中服务端不主动发消息，是典型的"请求-响应"模型，
和上周那种发布订阅（talker 不管有没有人听都发）完全不一样。

---

## 任务二：搭车体和传感器的 TF 树

### 2.1 要搭的树

```
odom
└── base_link
    ├── laser
    ├── imu_link
    └── camera_link
        └── camera_optical_frame
```

`odom → base_link` 是动态的（车在动），下面那些是静态的（传感器装在车上的位置不变）。

先把服务端停掉，保留 roscore，然后按任务书设成使用系统时间：

```
rosparam set /use_sim_time false
```

### 2.2 动态变换：订阅小乌龟位姿

`scripts/pose_to_tf.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
import tf2_ros
import geometry_msgs.msg
from tf.transformations import quaternion_from_euler
from turtlesim.msg import Pose


class PoseToTf(object):
    def __init__(self):
        self.br = tf2_ros.TransformBroadcaster()
        self.origin = None
        self.tf_msg = geometry_msgs.msg.TransformStamped()
        self.tf_msg.header.frame_id = 'odom'
        self.tf_msg.child_frame_id = 'base_link'
        rospy.Subscriber('/turtle1/pose', Pose, self.callback)

    def callback(self, pose):
        if self.origin is None:
            self.origin = (pose.x, pose.y)
            rospy.loginfo("记录平移原点(第一帧): x=%.3f, y=%.3f", pose.x, pose.y)

        self.tf_msg.header.stamp = rospy.Time.now()
        self.tf_msg.transform.translation.x = pose.x - self.origin[0]
        self.tf_msg.transform.translation.y = pose.y - self.origin[1]
        self.tf_msg.transform.translation.z = 0.0

        q = quaternion_from_euler(0.0, 0.0, pose.theta)
        self.tf_msg.transform.rotation.x = q[0]
        self.tf_msg.transform.rotation.y = q[1]
        self.tf_msg.transform.rotation.z = q[2]
        self.tf_msg.transform.rotation.w = q[3]

        self.br.sendTransform(self.tf_msg)


if __name__ == '__main__':
    rospy.init_node('pose_to_tf')
    PoseToTf()
    rospy.loginfo("pose_to_tf 已启动: 发布 odom -> base_link")
    rospy.spin()
```

**几个关键点**：

以小乌龟第一帧的 (x, y) 作为原点，之后每帧减掉它，这样 odom 就固定在出发位置，
不会一开始就偏移到 (5.54, 5.54)。

平面运动只有偏航角，所以用 `quaternion_from_euler(0, 0, theta)` 转成四元数，
roll 和 pitch 都是 0，z 方向平移也是 0——这就是"用平面运动描述车体"。

时间戳用 `rospy.Time.now()`，因为用的是系统时间。

![pose_to_tf 运行](../images/04-tf-posetf.png)

*图 4：pose_to_tf 启动并记录了平移原点*

### 2.3 静态变换：传感器的安装位姿

传感器的安装关系我用 `static_transform_publisher` 写在 launch 文件里，
放在 `launch/static_tf.launch`：

```xml
<launch>
  <!-- 雷达：车体前方 0.10 m，上方 0.20 m，与车体同向 -->
  <node pkg="tf2_ros" type="static_transform_publisher"
        name="tf_base_to_laser"
        args="0.10 0 0.20 0 0 0 base_link laser" />

  <!-- IMU：车体中心正上方 0.05 m -->
  <node pkg="tf2_ros" type="static_transform_publisher"
        name="tf_base_to_imu"
        args="0 0 0.05 0 0 0 base_link imu_link" />

  <!-- 相机：沿 X 前移 0.20 m、沿 Z 上移 0.30 m，与车体同向 -->
  <node pkg="tf2_ros" type="static_transform_publisher"
        name="tf_base_to_camera"
        args="0.20 0 0.30 0 0 0 base_link camera_link" />

  <!-- 相机光学坐标系：按 REP 103，x 向右、y 向下、z 向前 -->
  <node pkg="tf2_ros" type="static_transform_publisher"
        name="tf_camera_to_optical"
        args="0 0 0 -1.5707963 0 -1.5707963 camera_link camera_optical_frame" />
</launch>
```

![静态 TF 启动](../images/05-tf-static-launch.png)

*图 5：roslaunch 一次性起了四个 static_transform_publisher*

**各静态变换的父、子、平移和方向**：

| 父坐标系 | 子坐标系 | 三维平移 (x, y, z) | 方向 (rpy) |
| :--- | :--- | :--- | :--- |
| base_link | laser | 0.10, 0, 0.20 | 0, 0, 0 |
| base_link | imu_link | 0, 0, 0.05 | 0, 0, 0 |
| base_link | camera_link | 0.20, 0, 0.30 | 0, 0, 0 |
| camera_link | camera_optical_frame | 0, 0, 0 | -90°, 0, -90° |

相机沿车体 X 轴前移 0.20 m、沿 Z 轴上移 0.30 m，方向和车体一致，
这是任务书要求的，留到任务 3 里对比。

**相机光学坐标系的三个轴指向**（按 REP 103）：`z` 轴指向前方（和车体 x 一致），
`x` 轴指向右侧（和车体 -y 一致），`y` 轴指向下方（和车体 -z 一致）。
所以光学坐标系相对 camera_link 要绕 Z 转 -90°、再绕 X 转 -90°，
对应 rpy 就是 `-1.5708 0 -1.5708`。

### 2.4 看运动前后的读数

启动 turtlesim、pose_to_tf 和静态 TF，先不动，查一次 odom 到相机光学坐标系的位姿：

```
rosrun tf tf_echo odom camera_optical_frame
```

![运动前](../images/06-tf-before.png)

*图 6：还没动的时候，odom 到 camera_optical_frame 只有安装偏移 [0.200, 0.000, 0.300]*

然后用键盘控制让小乌龟前进并转向：

![移动](../images/07-tf-moved.png)

*图 7：小乌龟走到 (7.06, 7.88)，朝向 1.98 rad*

再查一次同样的变换：

![运动后](../images/08-tf-after.png)

*图 8：平移变成 [5.704, -2.235, 0.300]，偏航变成 -127.31°，说明车体动了*

**从 odom 到 camera_optical_frame 经过哪些坐标系**：路径是
`odom → base_link → camera_link → camera_optical_frame`，一共三段变换。

**车体运动会改变哪些相对位姿**：只改变 `odom → base_link` 这一段
（平移和偏航都在变）。`base_link → camera_link` 和 `camera_link → camera_optical_frame`
都是安装关系，车怎么动它们都不变。验证一下：

![base 到 camera](../images/09-tf-base-camera.png)

*图 9：base_link 到 camera_link 一直是 [0.200, 0.000, 0.300]，rpy 全 0*

![base 到光学](../images/10-tf-base-optical.png)

*图 10：base_link 到 camera_optical_frame 是 [0.200, 0.000, 0.300]，rpy [-90°, 0, -90°]，时间戳是 0.000（静态变换没有时间）*

![base 到激光](../images/11-tf-base-laser.png)

*图 11：base_link 到 laser 是 [0.100, 0.000, 0.200]*

### 2.5 用 view_frames 生成 TF 树图

```
rosrun tf view_frames
```

![view_frames 输出](../images/12-tf-viewframes.png)

*图 12：Listening to /tf for 5.0 seconds，然后生成 frames.pdf*

生成的 `frames.pdf` 是这样的：

![TF 树](../images/13-tf-tree.png)

*图 13：frames.pdf 里的 TF 树结构*

从图上能看出两点：所有分支都是连通的（odom 能走到最底下的 camera_optical_frame），
每个子坐标系只有一个父坐标系（laser、imu_link、camera_link 的父都是 base_link，
camera_optical_frame 的父是 camera_link）。图上还标了发布者：
`odom → base_link` 是 `/pose_to_tf`，平均 62.7 Hz；其余几条是
`/tf_base_to_laser`、`/tf_base_to_imu`、`/tf_base_to_camera`、`/tf_camera_to_optical`，
平均 10000 Hz，最近变换时间戳是 0.000——这就是静态变换的特征。

---

## 任务三：在 RViz 里对比参考系

保持任务 2 的 TF 树发布，另开一个终端跑 `rosrun rviz rviz`。

### 3.1 Fixed Frame 设为 odom

在 Global Options 里把 Fixed Frame 改成 `odom`，加一个 TF 显示（勾上 Show Axes
和 Show Names），再加一个 Axes 显示、Reference Frame 设为 `camera_link`。

为了让两个坐标系分得开，先把小乌龟走开一段：

```
timeout 3 rostopic pub -r 10 /turtle1/cmd_vel geometry_msgs/Twist \
'{linear: {x: 1.0}, angular: {z: 0.6}}'
```

![Fixed Frame = odom](../images/14-rviz-odom.png)

*图 14：Fixed Frame 为 odom，左上角是 odom 原点，右下角是车体和相机的坐标系*

这时 odom 固定在原点，车体坐标系（base_link）跑到了右下方，
说明相对 odom 的位置变了。

### 3.2 Fixed Frame 改为 base_link

把 Fixed Frame 改成 `base_link`：

![Fixed Frame = base_link](../images/15-rviz-base.png)

*图 15：Fixed Frame 为 base_link，车体坐标系变成原点，相机坐标系贴在它旁边*

这时 base_link 变成了原点，相机坐标系就在它前方 0.2 m、上方 0.3 m 的位置。
odom 反而跑到了别处。

**两种显示各自的参考系**：图 14 以 odom 为基准，看的是"车相对出发点在哪"；
图 15 以 base_link（车体）为基准，看的是"相机装在车上的哪儿"。

**相机相对车体的安装关系为什么保持一致**：因为 `base_link → camera_link`
是静态变换，数值固定为 (0.20, 0, 0.30)，不管 Fixed Frame 换成什么、
车体怎么动，这两个坐标系之间的相对位置永远不变。变的只是它们一起相对
odom 的位置——这就是静态变换和动态变换的区别。

---

## 任务四：四轮仿真车 + 录包回放

### 4.1 场景文件

从空世界开始，只留地面和太阳光。我把它存成 `worlds/week3.world`，
通过 `world_name` 参数重载。

这里踩了个坑：一开始地面和光源用的是 `<include><uri>model://ground_plane</uri></include>`，
Gazebo 会去模型数据库下载模型，虚拟机里网络一卡，整个界面就停在 "Preparing your world"
不动了。后来改成**内联 SDF** 定义，不再引用 `model://`，就秒开了。

### 4.2 车模

用 Xacro 写，放在 `urdf/week3_car.xacro`。参数化了几何尺寸：

```xml
<xacro:property name="chassis_len"  value="0.42"/>
<xacro:property name="chassis_wid"  value="0.26"/>
<xacro:property name="chassis_hgt"  value="0.12"/>
<xacro:property name="chassis_mass" value="5.0"/>

<xacro:property name="wheel_r"      value="0.06"/>
<xacro:property name="wheel_w"      value="0.035"/>
<xacro:property name="wheel_mass"   value="0.35"/>

<xacro:property name="wheel_x"      value="0.13"/>
<xacro:property name="wheel_y"      value="0.115"/>
<xacro:property name="wheel_z"      value="-0.06"/>
```

底盘是一个 box，四个轮子是 cylinder（绕 x 轴转 90° 让轴心朝 y），
每个轮子一个 `continuous` 关节，轴是 `0 1 0`：

```xml
<xacro:macro name="wheel_link" params="name x y">
  <link name="${name}">
    <visual>
      <origin xyz="0 0 0" rpy="${pi/2} 0 0"/>
      <geometry><cylinder radius="${wheel_r}" length="${wheel_w}"/></geometry>
    </visual>
    <collision>
      <origin xyz="0 0 0" rpy="${pi/2} 0 0"/>
      <geometry><cylinder radius="${wheel_r}" length="${wheel_w}"/></geometry>
    </collision>
    <inertial>
      <mass value="${wheel_mass}"/>
      <inertia
        ixx="${wheel_mass*(3.0*wheel_r*wheel_r + wheel_w*wheel_w)/12.0}"
        ixy="0.0" ixz="0.0"
        iyy="${wheel_mass*wheel_r*wheel_r/2.0}"
        iyz="0.0"
        izz="${wheel_mass*(3.0*wheel_r*wheel_r + wheel_w*wheel_w)/12.0}"/>
    </inertial>
  </link>
  <joint name="joint_${name}" type="continuous">
    <parent link="base_link"/>
    <child link="${name}"/>
    <origin xyz="${x} ${y} ${wheel_z}" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
  </joint>
</xacro:macro>
```

惯量按圆柱体公式算：绕轴心是 `m*r²/2`，垂直方向是 `m(3r²+h²)/12`。
质量、视觉、碰撞三者都设上，不然 Gazebo 里会飘或者穿模。

Xacro 能正常解析：

![URDF 检查](../images/16-urdf-check.png)

*图 16：xacro 生成 201 行 URDF，文件都放到 urdf/、worlds/、launch/ 下*

### 4.3 驱动插件

用 `gazebo_ros_skid_steer_drive`，配置四个轮关节：

```xml
<plugin name="skid_steer_drive" filename="libgazebo_ros_skid_steer_drive.so">
  <updateRate>50.0</updateRate>
  <robotNamespace>/</robotNamespace>

  <leftFrontJoint>joint_front_left</leftFrontJoint>
  <leftRearJoint>joint_rear_left</leftRearJoint>
  <rightFrontJoint>joint_front_right</rightFrontJoint>
  <rightRearJoint>joint_rear_right</rightRearJoint>

  <wheelSeparation>${2.0*wheel_y}</wheelSeparation>
  <wheelDiameter>${2.0*wheel_r}</wheelDiameter>
  <torque>20.0</torque>

  <commandTopic>cmd_vel</commandTopic>
  <odometryTopic>odom</odometryTopic>
  <odometryFrame>odom</odometryFrame>
  <odometryRate>20.0</odometryRate>
  <robotBaseFrame>base_link</robotBaseFrame>
</plugin>
```

这里也是踩坑的地方。我一开始按 `diff_drive` 的写法只给了 `leftJoint` 和 `rightJoint`
两个关节，启动时报一堆警告：

```
WARN: GazeboRosSkidSteerDrive Plugin (ns = /) missing <leftFrontJoint>, defaults to "left_front_joint"
WARN: ... missing <rightFrontJoint>, defaults to "right_front_joint"
WARN: ... missing <leftRearJoint>, defaults to "left_rear_joint"
WARN: ... missing <rightRearJoint>, defaults to "right_rear_joint"
Segmentation fault (core dumped)
```

原来这个插件要的是**四个**关节，左右各前后一个，缺了就直接段错误崩溃。
改成四个关节名之后，输出变成 `Spawn status: SpawnModel: Successfully spawned entity`，
警告也只剩 covariance 那些无关紧要的默认值提示。

**关于 odom → base_link 的 TF**：任务书要求"开启插件的 odom → base_link TF 发布"，
但我查了插件的 .so，它里面只有 `odometryTopic`、`odometryFrame` 这些参数，
**根本没有 publishOdomTF 这类开关**，也就是说这个版本的插件只发 `/odom` 不发 TF。
所以我自己补了一个节点 `scripts/odom_to_tf.py`：

```python
class OdomToTf(object):
    def __init__(self):
        self.br = tf2_ros.TransformBroadcaster()
        self.tf_msg = geometry_msgs.msg.TransformStamped()
        self.tf_msg.header.frame_id = 'odom'
        self.tf_msg.child_frame_id = 'base_link'
        rospy.Subscriber('/odom', Odometry, self.callback)

    def callback(self, msg):
        self.tf_msg.header.stamp = msg.header.stamp
        p = msg.pose.pose.position
        q = msg.pose.pose.orientation
        self.tf_msg.transform.translation.x = p.x
        self.tf_msg.transform.translation.y = p.y
        self.tf_msg.transform.translation.z = p.z
        self.tf_msg.transform.rotation.x = q.x
        self.tf_msg.transform.rotation.y = q.y
        self.tf_msg.transform.rotation.z = q.z
        self.tf_msg.transform.rotation.w = q.w
        self.br.sendTransform(self.tf_msg)
```

订阅 `/odom`，把位姿转播成 TF。补上之后 `rostopic hz /tf` 稳定在 50 Hz。

### 4.4 启动并开起来

`launch/week3_gazebo.launch` 做四件事：用 world_name 载入场景、解析 xacro、
生成车模（抬高 0.12 m 让轮子刚好接地）、启动 robot_state_publisher 和 odom_to_tf。

```
roslaunch beginner_tutorials week3_gazebo.launch
```

车模在场景里长这样：

![Gazebo 车模](../images/17-gazebo-car.png)

*图 17：四轮车在 week3.world 场景里，蓝色底盘加四个黑色轮子*

然后开键盘控制：

```
rosrun teleop_twist_keyboard teleop_twist_keyboard.py
```

![键盘控制](../images/18-gazebo-teleop.png)

*图 18：teleop_twist_keyboard 的按键说明，i 前进、j 左转、l 右转、k 停止*

用 i、j、l、k 让车前进、转向、停车。观察 `/clock` 是随着仿真运行在走的，
`/odom` 和 `/tf` 也在跟着更新。

### 4.5 录包

一边开一边录：

```
rosbag record -O ~/week3_drive.bag /cmd_vel /odom /tf /tf_static
```

录完用 `rosbag info` 看：

![rosbag info](../images/19-rosbag-info.png)

*图 19：74 秒、7558 条消息，四个话题都在*

**录制的话题和含义**：

| 话题 | 条数 | 类型 | 保存什么 |
| :--- | ---: | :--- | :--- |
| /cmd_vel | 87 | geometry_msgs/Twist | 键盘发出的速度指令（线速度 x、角速度 z） |
| /odom | 3735 | nav_msgs/Odometry | 车体的位姿和速度估计，来自轮子编码器的里程计 |
| /tf | 3735 | tf2_msgs/TFMessage | 动态坐标变换，主要是 odom → base_link |
| /tf_static | 1 | tf2_msgs/TFMessage | 静态变换（车体到轮子那些），只发一次 |

### 4.6 关掉 Gazebo，只用 RViz 回放

先停 Gazebo、键盘控制和 TF 发布进程，**保留 ROS Master**，然后设为仿真时间：

```
pkill -9 gzserver
rosparam set /use_sim_time true
```

打开 RViz，Fixed Frame 设 odom，加 TF 显示和订阅 `/odom` 的 Odometry 显示，
把 Odometry 的 Keep 调到 200（保留多帧位姿，才能看出轨迹）。

然后带时钟回放：

```
rosbag play --clock ~/week3_drive.bag
```

![RViz 回放](../images/20-rviz-playback.png)

*图 20：Gazebo 已关闭，RViz 里回放出红色的里程计轨迹，末端是车体当前坐标系*

能看到一条从原点延伸出去的红色轨迹，末端有个坐标轴——那是车体当前的位姿。
轨迹是 Odometry 显示保留历史帧画出来的。

**回放时仿真时钟来自哪里**：`--clock` 让 rosbag play 把 bag 里记录的时间戳
发布到 `/clock` 话题上；RViz 因为 `use_sim_time` 设成了 true，会去订阅 `/clock`
而不是用系统时间。所以回放时 RViz 的"现在"完全由 bag 的时间轴驱动，
进度条走多快、坐标变换的时间戳，全都跟着 `/clock` 走。

---

## 踩的坑

### 5.1 `add_message_files` 找不到 msg 目录

编译时报：

```
CMake Error at .../genmsg-extras.cmake:94 (message):
  add_message_files() directory not found:
  /home/ubuntu/catkin_ws/src/beginner_tutorials/msg
```

原因是 `.srv` 文件要用 `add_service_files`，不是 `add_message_files`。
后者专门处理 `.msg`，它默认去 `msg/` 目录找文件，我只建了 `srv/`，所以报错。

### 5.2 Gazebo 卡在 Preparing your world

场景文件里用了 `model://ground_plane` 和 `model://sun`，
Gazebo 要去模型数据库下载，虚拟机网络慢，界面就卡在加载页不动。

改成内联 SDF 定义地面和光源之后，不再有任何网络请求，秒开。

### 5.3 驱动插件少关节名直接段错误

上面 4.3 说过：只给 `leftJoint`/`rightJoint` 时插件找不到关节，
先警告再 `Segmentation fault`。补成四个关节名（左前、左后、右前、右后）就好了。

### 5.4 插件不发 TF

`gazebo_ros_skid_steer_drive` 这个版本只发 `/odom`，不发 TF。
用 `strings` 查 .so 才发现根本没有 `publishOdomTF` 这样的参数。
补一个 `odom_to_tf.py` 节点把里程计转成 TF。

### 5.5 rosbag play 卡在 Opening

第一次回放时 `rosbag play --clock` 打印完 `Opening /tmp/week3_drive.bag` 就没动静了。
把回放放到前台、并确认 RViz 已经启动完成后再跑就正常了——
看起来是 RViz 还没准备好、`/clock` 没人订阅时回放会等。

---

## 小结

### 6.1 这周理解了什么

**服务 vs 话题**：上周的 talker/listener 是"发出去就完事"，谁听谁不听它不管；
这周的服务是"你问我答"，客户端必须等结果。两种模型解决不同问题：
持续的数据流用话题，一次性的计算请求用服务。

**静态 TF 和动态 TF**：`static_transform_publisher` 发出来的时间戳是 0，
数值永远不变；`TransformBroadcaster` 发的时间戳是当前时间，每帧都变。
RViz 里换 Fixed Frame 之所以能把同一棵树看出不同效果，就是因为每条边的
"变或不变"性质不同。

**TF 树的约束**：每个子坐标系只能有一个父坐标系，否则树就变成了图，TF 无法解析。
view_frames 生成的图能直观验证这一点。

**仿真时间和系统时间**：跑 Gazebo 时必须 `use_sim_time=true`，
否则 RViz 用真实时间、数据用仿真时间，两者对不上，TF 会报 "extrapolation into the future"。
关掉 Gazebo 回放时同样要设成 true，并且用 `rosbag play --clock` 喂时钟。

### 6.2 下周打算

这周三部分（服务、TF、Gazebo）都是为后面的小车任务打基础。
下周打算往车体模型和传感器数据上走：把相机和雷达真正接到车模上，
让 `/scan` 和 `/camera/image_raw` 有数据，再试试用 TF 把相机坐标系里的点
转到 odom 坐标系——定点巡检和拍照应该都要用到这套东西。

---

## 附：文件说明

| 路径 | 内容 |
| :--- | :--- |
| `srv/AddTwoInts.srv` | 求和服务定义 |
| `scripts/add_two_ints_server.py` | 服务端 |
| `scripts/add_two_ints_client.py` | 客户端 |
| `scripts/pose_to_tf.py` | 订阅小乌龟位姿，发布 odom→base_link |
| `scripts/odom_to_tf.py` | 把 Gazebo 的 /odom 转成 TF |
| `urdf/week3_car.xacro` | 四轮车模型 |
| `worlds/week3.world` | 简单场景 |
| `launch/week3_gazebo.launch` | 启动 Gazebo + 车模 |
| `launch/static_tf.launch` | 四个静态变换 |
| `launch/rviz_odom.rviz`、`rviz_base.rviz`、`rviz_playback.rviz` | RViz 配置 |
| `bags/week3_drive.bag` | 录制的运动数据 |
| `frames.pdf` | TF 树图 |

本报告里的命令输出和截图都是实际跑出来的。截图来自 Ubuntu 20.04.6 虚拟机里的
真实终端和窗口，没有拼接或修改。
