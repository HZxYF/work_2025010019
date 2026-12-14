#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 2：订阅 /turtle1/pose，发布 odom -> base_link 的动态 TF

以小乌龟第一帧的 (x, y) 作为平移原点，yaw 作为偏航角，
时间戳用当前 ROS 时间。这样 odom 就是小乌龟出发时的那一点。
"""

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
