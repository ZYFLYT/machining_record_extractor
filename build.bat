@echo off
chcp 65001 >nul
title 零件加工记录提取工具 - 一键打包脚本

echo ========================================
echo   零件加工记录提取工具 - 一键打包
echo ========================================
echo.

REM 检查当前目录是否正确
if not exist main.py (
    echo [WARNING] 没找到 main.py（现在还没写，等代码写完再跑这个脚本）
    echo.
)

REM 检查 PyInstaller 是否安装
where pyinstaller >nul 2>nul
if errorlevel 1 (
    echo [ERROR] 没安装 PyInstaller！
    echo [INFO]  正在自动安装 PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo [ERROR] 安装失败！请手动执行：pip install pyinstaller
        pause
        exit /b 1
    )
)

REM 清理旧的打包产物
echo [INFO] 清理旧的打包缓存...
if exist build ( rd /s /q build )
if exist dist  ( rd /s /q dist )
if exist "加工记录提取工具.spec" ( del /q "加工记录提取工具.spec" )

REM 开始打包
echo.
echo [INFO] 开始打包（预计 30-60 秒，请耐心等待）...
echo.

REM ======================================================
REM  核心打包命令（如果你懂参数，可以在下面修改）
REM  --onefile     : 打包成单个 exe 文件（发别人方便）
REM  --windowed    : 不显示黑色命令行窗口（必须加！）
REM  --icon        : 自定义图标（如果没有 icon.ico 就注释掉这一行）
REM  --name        : 生成的 exe 文件名
REM  --clean       : 打包前清空缓存
REM  --hidden-import : 手动指定找不到的模块（如果需要再加）
REM ======================================================

if exist resources\icon.ico (
    echo [INFO] 检测到图标文件，使用自定义图标
    pyinstaller --onefile --windowed --icon=resources/icon.ico --name=加工记录提取工具 --clean main.py
) else (
    echo [INFO] 没找到图标文件，使用默认 Python 图标
    echo [TIP]  把 .ico 图标放到 resources\icon.ico 可以自定义程序图标
    pyinstaller --onefile --windowed --name=加工记录提取工具 --clean main.py
)

REM 检查打包结果
if errorlevel 1 (
    echo.
    echo [ERROR] 打包失败！请查看上方报错信息
    echo [TIP]   先试试去掉 --windowed 重新打包，看黑窗里的具体报错
    pause
    exit /b 1
)

REM 完成
echo.
echo ========================================
echo   打包成功！
echo ========================================
echo.
echo exe 文件位置：dist\加工记录提取工具.exe
echo.
echo 下一步：
echo   1. 双击 dist\加工记录提取工具.exe 测试功能
echo   2. 拷到另一台没装 Python 的电脑测试
echo   3. OK 就可以发给你爸爸了！
echo.
pause

REM 打包完成后自动打开 dist 文件夹
explorer dist
