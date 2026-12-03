// Week1 实训 —— VSCode 中运行 C++ Hello World
// 编译：g++ -std=c++17 -g -Wall -Wextra hello.cpp -o bin/app.exe

#include <iostream>
#include <string>
#include <vector>

int main() {
    // 1) 最基本的 Hello World
    std::cout << "Hello World!" << std::endl;

    // 2) 打印编译器信息，证明工具链配置正确
    std::cout << "---------------------------------------" << std::endl;
    std::cout << "C++ standard : " << __cplusplus << std::endl;

#ifdef __GNUC__
    std::cout << "Compiler     : GCC " << __GNUC__ << "."
              << __GNUC_MINOR__ << "." << __GNUC_PATCHLEVEL__ << std::endl;
#endif

#ifdef __MINGW64__
    std::cout << "Target       : MinGW-w64 (64-bit)" << std::endl;
#endif

    std::cout << "Build date   : " << __DATE__ << " " << __TIME__ << std::endl;
    std::cout << "---------------------------------------" << std::endl;

    // 3) 一个极简的 STL 用例，确认标准库可用
    std::vector<std::string> langs{"C++", "Git", "Markdown"};
    std::cout << "Week1 tasks  : ";
    for (std::size_t i = 0; i < langs.size(); ++i) {
        std::cout << langs[i] << (i + 1 < langs.size() ? " / " : "");
    }
    std::cout << std::endl;

    return 0;
}
