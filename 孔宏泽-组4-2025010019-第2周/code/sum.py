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
