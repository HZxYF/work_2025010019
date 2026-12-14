#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 4.4：订阅者 listener —— 订阅 /chatter 并打印收到的消息"""

import rospy
from std_msgs.msg import String


def callback(data):
    # 回调函数：每收到一条消息就被调用一次
    rospy.loginfo(rospy.get_caller_id() + "I heard %s", data.data)


def listener():
    # anonymous=True：多个 listener 同时运行时，节点名不会冲突
    rospy.init_node('listener', anonymous=True)

    # 订阅 chatter 话题，消息类型 String，收到后交给 callback 处理
    rospy.Subscriber("chatter", String, callback)

    # rospy.spin() 让程序保持运行，等待回调，直到 Ctrl+C
    rospy.spin()


if __name__ == '__main__':
    listener()
