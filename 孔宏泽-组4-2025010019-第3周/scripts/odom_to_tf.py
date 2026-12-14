#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 4：把 /odom 转成 odom -> base_link 的 TF

说明：Ubuntu 20.04 自带的 gazebo_ros_skid_steer_drive 插件只发布
nav_msgs/Odometry，不提供 TF 发布开关（.so 里没有 publishOdomTF 参数）。
因此这里用 tf2_ros 把里程计位姿转播成 TF，效果与插件发布 TF 相同。
"""

import rospy
import tf2_ros
import geometry_msgs.msg
from nav_msgs.msg import Odometry


class OdomToTf(object):
    def __init__(self):
        self.br = tf2_ros.TransformBroadcaster()

        self.tf_msg = geometry_msgs.msg.TransformStamped()
        self.tf_msg.header.frame_id = 'odom'
        self.tf_msg.child_frame_id = 'base_link'

        rospy.Subscriber('/odom', Odometry, self.callback)
        rospy.loginfo("odom_to_tf 已启动: /odom -> TF(odom, base_link)")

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


if __name__ == '__main__':
    rospy.init_node('odom_to_tf')
    OdomToTf()
    rospy.spin()
