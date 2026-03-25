#!/bin/bash

# 岗位趋势预测优化脚本

echo "====== 岗位趋势预测优化 ======"
echo "该脚本将训练模型并测试优化后的预测功能"

# 创建模型目录
if [ ! -d "models" ]; then
    echo "创建模型目录..."
    mkdir -p models
fi

# 1. 训练模型
echo -e "\n===== 第一步：训练模型 ====="
echo "训练C/C++类型岗位的模型..."
python train_cpp_model.py

# 等待用户按键继续
echo -e "\n训练完成，按任意键继续..."
read -n 1 -s

# 2. 测试预测功能
echo -e "\n===== 第二步：测试预测功能 ====="
echo "运行预测测试..."
python test_job_trend.py

# 等待用户按键继续
echo -e "\n测试完成，按任意键继续..."
read -n 1 -s

# 3. 应用优化
echo -e "\n===== 第三步：应用优化 ====="
echo "岗位趋势预测功能已经优化，可以在Web界面中使用"
echo "优化内容包括："
echo "- 增强了数据预处理和异常值处理"
echo "- 改进了短期预测算法，更好地捕捉周期性模式"
echo "- 优先使用性能最佳的Holt-Winters模型进行长期预测"
echo "- 增加了预测结果合理性检查，避免违背直觉的预测"
echo "- 添加了模型回退和替代机制，提高预测的稳定性"

# 完成
echo -e "\n===== 优化完成 ====="
echo "请启动服务器并访问岗位趋势预测页面查看效果"
echo "命令：python manage.py runserver"

# 可选：自动启动服务器
echo -e "\n是否要立即启动服务器？(y/n)"
read -n 1 -s answer
if [ "$answer" = "y" ]; then
    echo -e "\n启动服务器..."
    python manage.py runserver
else
    echo -e "\n脚本执行完毕，谢谢使用！"
fi 