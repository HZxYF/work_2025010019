# work_2025010019

2026 学生实习 · 小组 4 · 孔宏泽 · 2025010019

实习方向：基于小车的定点巡检与拍照

---

## 仓库结构

每周作业按「姓名-组号-学号-周次」组织，每周一个文件夹，内部固定三层：

```
work_2025010019/
└── 孔宏泽-组4-2025010019-第1周/
    ├── code/      代码工程（可复现）
    ├── doc/       实操文档（md 格式）
    └── imgs/      截图证据
```

## 各周进度

| 周次 | 主题 | 状态 |
| :--- | :--- | :--- |
| 第 1 周 | 双系统安装 + VSCode/C++ 环境 + Git 基础 + Markdown 报告 | ✅ 已提交 |

## 第 1 周内容概要

- **环境搭建**：VMware 虚拟机内完成 Ubuntu 20.04.6 LTS 安装（4 GB / 2 vCPU / 40 GB）；
  Windows 侧配置 w64devkit 工具链（GCC 16.2.0 + GDB 18.1 + Make 4.4.1）
- **VSCode**：C/C++ 扩展 + `tasks.json` / `launch.json` / `c_cpp_properties.json` 三件套
- **C++ 验证**：Windows 与 Ubuntu 双端 Hello World 编译运行通过，GDB 断点调试通过
- **Git**：init / add / commit / branch -M main / .gitignore 生效验证
- **Markdown**：按四段式（任务 / 实现过程 / 结果展示 / 感悟心得）撰写实验报告

详细文档见 [`孔宏泽-组4-2025010019-第1周/doc/`](./孔宏泽-组4-2025010019-第1周/doc/)

---

## 环境说明

| 项目 | 配置 |
| :--- | :--- |
| 宿主机 | Windows 11 家庭版 25H2（build 26200） |
| CPU / 内存 | Intel Core i7-14650HX / 15.7 GB |
| 虚拟化 | VMware Workstation 17.6.3 |
| Linux | Ubuntu 20.04.6 LTS（Kernel 5.15.0-139） |
| C++ 工具链 | w64devkit 2.11.0（GCC 16.2.0） / Ubuntu g++ 9.4.0 |
