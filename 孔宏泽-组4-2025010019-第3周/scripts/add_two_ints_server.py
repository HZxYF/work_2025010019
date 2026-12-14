#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 1：两整数求和的服务端

注册 /add_two_ints 服务，收到请求后计算 a+b 并把结果放进响应返回。
rospy.spin() 让节点常驻，可以连续处理多个请求。
"""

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
