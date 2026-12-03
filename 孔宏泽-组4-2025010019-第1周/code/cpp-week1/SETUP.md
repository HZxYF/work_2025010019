# Week1 —— VSCode + C++ 编译环境配置说明

> 适用：Windows 11 x64 / VSCode 1.144.0 / MinGW-w64 (w64devkit 2.11.0)
> 工程目录：`C:\Users\18747\Documents\cpp-week1`

---

## 1. 环境清单

| 组件 | 版本 | 路径 |
|---|---|---|
| 操作系统 | Windows 11 x64 | — |
| VSCode | 1.144.0 | `D:\数学\Microsoft VS Code\` |
| C/C++ 扩展 | ms-vscode.cpptools 1.35.6 | VSCode 扩展目录 |
| C/C++ 编译器 | GCC 16.2.0 (MinGW-w64) | `C:\dev\w64devkit\bin\g++.exe` |
| 调试器 | GDB 18.1 | `C:\dev\w64devkit\bin\gdb.exe` |
| 构建工具 | GNU Make 4.4.1 | `C:\dev\w64devkit\bin\make.exe` |

> 为什么选 MinGW-w64 而不是 Visual Studio 编译器：w64devkit 是绿色便携包，解压即用、
> 不写注册表、不改系统组件，且与之后 Ubuntu 下的 `g++` 命令行完全一致，
> 同一套 `tasks.json` 逻辑可以迁移到 Linux 侧，减少环境差异带来的困惑。

---

## 2. 安装步骤

### 2.1 获取工具链

到 <https://github.com/skeeto/w64devkit/releases> 下载自解压包
`w64devkit-x64-2.11.0.7z.exe`（约 69 MB），解压到 `C:\dev\`：

```powershell
New-Item -ItemType Directory -Force -Path "C:\dev" | Out-Null
& "$env:TEMP\w64devkit-x64-2.11.0.7z.exe" -y -o"C:\dev"
```

得到 `C:\dev\w64devkit\`，其下 `bin\` 存放全部可执行程序。

### 2.2 加入 PATH

把 `C:\dev\w64devkit\bin` 追加到**用户**环境变量 Path（非系统级，避免影响全局）：

```powershell
$bin = "C:\dev\w64devkit\bin"
$old = [Environment]::GetEnvironmentVariable('Path','User')
if (($old -split ';') -notcontains $bin) {
    [Environment]::SetEnvironmentVariable('Path', $old.TrimEnd(';') + ';' + $bin, 'User')
}
```

**验证**（重开终端后）：

```powershell
g++ --version      # 应输出 g++ (GCC) 16.2.0
gdb --version      # 应输出 GNU gdb (GDB) 18.1
make --version     # 应输出 GNU Make 4.4.1
```

### 2.3 安装 VSCode 扩展

```powershell
code --install-extension ms-vscode.cpptools
```

或图形界面：左侧扩展面板 → 搜索 `C/C++` → 认准微软官方（发布者 `Microsoft`）→ Install。

---

## 3. 三个配置文件的作用

三者都在 `.vscode\` 目录下，**必须随工程一起提交**，否则换台机器就编不过。

### `tasks.json` —— 告诉 VSCode「怎么编译」

核心就是这一行命令：

```bash
g++ -std=c++17 -g -Wall -Wextra hello.cpp -o hello.exe
```

| 参数 | 含义 |
|---|---|
| `-std=c++17` | 按 C++17 标准编译 |
| `-g` | 生成调试符号，**没有它断点就失效** |
| `-Wall -Wextra` | 打开全部常用警告 |
| `-o hello.exe` | 指定输出文件名 |

`problemMatcher: "$gcc"` 是关键：它把 g++ 的报错文本解析成「问题」面板里
可点击的条目，错误信息因此能精确跳到对应源码行、并在编辑器里画红波浪线。

### `launch.json` —— 告诉 VSCode「怎么调试」

- `program`：要运行的可执行文件
- `miDebuggerPath`：GDB 的绝对路径（不配就用系统的，容易找错）
- `preLaunchTask`：启动前先跑 `build: g++ 编译当前文件`，保证调的是最新代码
- `externalConsole: false`：程序输出显示在 VSCode 内置终端里

### `c_cpp_properties.json` —— 告诉 IntelliSense「去哪找头文件」

只影响**代码补全和红波浪线**，不影响编译。`includePath` 指向 minGW 的头文件目录，
`intelliSenseMode` 设为 `windows-gcc-x64`，与真实编译器保持一致。

---

## 4. 使用方法

| 操作 | 快捷键 | 结果 |
|---|---|---|
| 编译 | `Ctrl + Shift + B` | 生成 `hello.exe` |
| 调试运行 | `F5` | 先编译再启动调试，可打断点 |
| 单步跳过 | `F10` | 执行一行，不进入函数 |
| 单步进入 | `F11` | 进入函数内部 |
| 继续 | `F5`（调试中） | 运行到下一个断点 |

**打断点**：在行号左侧灰色区域点一下，出现红点即成功。

---

## 5. 验证结果

`hello.cpp` 编译运行后预期输出：

```
Hello World!
---------------------------------------
C++ standard : 201703
Compiler     : GCC 16.2.0
Target       : MinGW-w64 (64-bit)
Build date   : Dec  1 2026 09:15:53
---------------------------------------
Week1 tasks  : C++ / Git / Markdown
```

其中 `C++ standard : 201703` 表明 `-std=c++17` 生效（201703 = C++17 的标准编号），
`GCC 16.2.0` 表明编译器正确被调用。

GDB 调试验证（在第 31 行 `for` 循环处下断点）：

```
(gdb) print langs.size()
$1 = 3
(gdb) print langs[0]
$1 = "C++"
```

---

## 6. 踩过的坑

| 现象 | 原因 | 解决 |
|---|---|---|
| `g++ : 无法将"g++"项识别为 cmdlet...` | PATH 改了但终端没重启，仍用旧环境 | 关掉 VSCode 和所有终端重开；VSCode 要用「重新加载窗口」刷新环境变量 |
| 编译报 `cannot open output file hello.exe: Permission denied` | 上一次运行的程序没退出，exe 被占用 | 关掉正在运行的程序窗口，或任务管理器结束进程 |
| 断点变灰色空心圈，提示「未绑定」 | 编译时没加 `-g`，或缺符号表 | 检查 `tasks.json` 的 args 里是否有 `-g`；确认 `program` 指向最新 exe |
| IntelliSense 报 `#include <iostream>` 找不到 | `c_cpp_properties.json` 的 `includePath` 或 `compilerPath` 写错 | 精确填 `C:/dev/w64devkit/bin/g++.exe`（**正斜杠**，或双反斜杠） |
| 中文输出乱码 | 源文件非 UTF-8，或控制台代码页不匹配 | 本工程源文件统一存为 **UTF-8**；在终端执行 `chcp 65001` |
| 调试启动报 `Unable to start debugging. GDB exited` | `miDebuggerPath` 路径错误或含中文/空格 | 用绝对路径 `C:/dev/w64devkit/bin/gdb.exe` |

---

## 7. 报告配图清单（按任务书要求）

1. VSCode 扩展面板中 **C/C++ 扩展已安装**
2. `hello.cpp` 源码 + 第 31 行红点断点
3. `Ctrl+Shift+B` 编译成功（输出面板无 error）
4. 内置终端中 `./hello.exe` 运行结果（Hello World）
5. F5 调试时**变量面板**显示 `langs` 的内容
6. `g++ --version` 与 `gdb --version` 的终端输出

---

## 8. 后续说明

任务书要求的是 **Ubuntu 20.04 双系统 + Ubuntu 下的 VSCode**。
本配置是在 Windows 侧搭的等效环境，好处是不用动磁盘分区就能先跑通 C++ 工具链。

若之后装好 Ubuntu，Linux 侧配置只需把 `tasks.json` 的 `command` 从
`C:/dev/w64devkit/bin/g++.exe` 改成 `g++`（系统包管理器装好的在 `/usr/bin/g++`），
其余 `args` 完全不变——这正是选 MinGW-w64 的迁移优势。
