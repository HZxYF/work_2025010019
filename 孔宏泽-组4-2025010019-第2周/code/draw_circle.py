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
