#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 1：两整数求和的客户端

用法: add_two_ints_client.py 3 5
先等 /add_two_ints 服务上线，再发请求，收到响应后打印结果。
"""

import sys

import rospy
from beginner_tutorials.srv import AddTwoInts


def add_two_ints_client(x, y):
    # 阻塞等待服务可用，最多等 30 秒
    rospy.wait_for_service('add_two_ints', timeout=30)

    try:
        # 建立服务代理，类型必须与服务端一致
        proxy = rospy.ServiceProxy('add_two_ints', AddTwoInts)
        rospy.loginfo("已连接服务，发送请求: a=%d, b=%d", x, y)
        resp = proxy(x, y)
        return resp.sum
    except rospy.ServiceException as e:
        rospy.logerr("服务调用失败: %s", e)
        return None


if __name__ == '__main__':
    if len(sys.argv) == 3:
        a = int(sys.argv[1])
        b = int(sys.argv[2])
        rospy.init_node('add_two_ints_client', anonymous=True)
        total = add_two_ints_client(a, b)
        if total is not None:
            rospy.loginfo("收到服务端返回: %d + %d = %d", a, b, total)
    else:
        print("用法: add_two_ints_client.py X Y")
