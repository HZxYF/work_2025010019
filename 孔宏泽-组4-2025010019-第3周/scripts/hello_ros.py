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
