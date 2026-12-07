#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 4.4：发布者 talker —— 向 /chatter 话题以 10 Hz 发布字符串"""

import rospy
from std_msgs.msg import String


def talker():
    # 创建 Publisher：话题名 chatter，消息类型 String
    # queue_size=10 表示订阅者处理不过来时最多缓存 10 条，超出则丢弃最旧的
    pub = rospy.Publisher('chatter', String, queue_size=10)

    # 初始化节点；anonymous=True 会给节点名加随机后缀，允许同时运行多个相同节点
    rospy.init_node('talker', anonymous=True)

    # 循环频率 10 Hz（每秒 10 次）
    rate = rospy.Rate(10)

    # rospy.is_shutdown() 在收到 Ctrl+C 后返回 True，循环随即退出
    while not rospy.is_shutdown():
        hello_str = "hello world %s" % rospy.get_time()
        # loginfo 同时输出到：终端、~/.ros/log 日志文件、/rosout 话题
        rospy.loginfo(hello_str)
        pub.publish(hello_str)
        rate.sleep()


if __name__ == '__main__':
    try:
        talker()
    except rospy.ROSInterruptException:
        pass
