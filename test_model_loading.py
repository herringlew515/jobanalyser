import os
import django
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boss.settings')
django.setup()

from myapp.utils.getJobTrendData import JobTrendPredictor

def test_model_loading():
    """测试训练好的模型加载功能"""
    print("=== 测试模型加载功能 ===")
    predictor = JobTrendPredictor()
    
    # 测试C/C++类型模型加载
    job_type = "C/C++"
    print(f"\n测试 {job_type} 类型模型加载:")
    
    # 测试短期预测
    print("\n1. 短期预测 (30天):")
    result_short = predictor.predict_future_trend(prediction_type='short_term', job_type=job_type)
    
    if 'model_info' in result_short:
        print(f"成功加载模型 - 类型: {result_short['model_info']['type']}")
        print(f"训练日期: {result_short['model_info']['trained_date']}")
        print(f"训练数据范围: {result_short['model_info']['training_data_range']}")
        print(f"训练集RMSE: {result_short['model_info']['metrics']['train_rmse']}")
        print(f"测试集RMSE: {result_short['model_info']['metrics']['test_rmse']}")
    else:
        print("未能加载模型，使用默认预测方法")
    
    # 打印历史数据和预测数据
    print(f"历史数据（最后5天）:", end=" ")
    for item in result_short['historical'][-5:]:
        print(f"({item['date']}: {item['count']})", end=" ")
    print("\n")
    
    print(f"预测数据（前5天）:", end=" ")
    for item in result_short['forecast'][:5]:
        print(f"({item['date']}: {item['count']})", end=" ")
    print("\n")
    
    # 测试长期预测
    print("\n2. 长期预测 (180天):")
    result_long = predictor.predict_future_trend(prediction_type='long_term', job_type=job_type)
    
    if 'model_info' in result_long:
        print(f"成功加载模型 - 类型: {result_long['model_info']['type']}")
    else:
        print("未能加载模型，使用默认预测方法")
    
    # 打印历史数据和预测数据
    print(f"历史数据（最后5天）:", end=" ")
    for item in result_long['historical'][-5:]:
        print(f"({item['date']}: {item['count']})", end=" ")
    print("\n")
    
    print(f"预测数据（前5天）:", end=" ")
    for item in result_long['forecast'][:5]:
        print(f"({item['date']}: {item['count']})", end=" ")
    print("\n")
    
    # 如果加载了模型，绘制预测图
    if 'model_info' in result_long:
        # 将数据转换为DataFrame进行可视化
        historical_data = pd.DataFrame([
            {'date': datetime.strptime(item['date'], '%Y-%m-%d %H:%M:%S'), 'count': item['count']} 
            for item in result_long['historical']
        ])
        historical_data.set_index('date', inplace=True)
        
        forecast_data = pd.DataFrame([
            {'date': datetime.strptime(item['date'], '%Y-%m-%d %H:%M:%S'), 'count': item['count']} 
            for item in result_long['forecast']
        ])
        forecast_data.set_index('date', inplace=True)
        
        # 绘制历史数据和预测数据
        plt.figure(figsize=(15, 8))
        plt.plot(historical_data.index, historical_data['count'], label='历史数据', color='blue')
        plt.plot(forecast_data.index, forecast_data['count'], label='预测数据', color='red', linestyle='--')
        
        plt.title(f'{job_type} 岗位数量预测 - 使用训练模型 ({result_long["model_info"]["type"]})')
        plt.xlabel('日期')
        plt.ylabel('岗位数量')
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        
        # 保存图表
        filename = f"{job_type.replace('/', '_')}_trained_model_prediction.png"
        plt.savefig(filename)
        print(f"\n预测结果图已保存为 '{filename}'")

def test_compare_methods():
    """比较不同预测方法的结果"""
    print("\n=== 比较不同预测方法 ===")
    predictor = JobTrendPredictor()
    job_type = "C/C++"
    
    # 获取带训练模型的预测
    result_trained = predictor.predict_future_trend(prediction_type='long_term', job_type=job_type)
    
    # 禁用模型加载，直接使用内置预测方法
    # 临时保存原方法
    original_load_model = predictor.load_model
    # 替换为返回None的方法
    predictor.load_model = lambda *args, **kwargs: None
    
    # 获取不使用训练模型的预测
    result_default = predictor.predict_future_trend(prediction_type='long_term', job_type=job_type)
    
    # 恢复原方法
    predictor.load_model = original_load_model
    
    # 将数据转换为DataFrame进行可视化
    historical_data = pd.DataFrame([
        {'date': datetime.strptime(item['date'], '%Y-%m-%d %H:%M:%S'), 'count': item['count']} 
        for item in result_default['historical']
    ])
    historical_data.set_index('date', inplace=True)
    
    # 准备各种预测结果
    forecast_methods = {
        '训练模型': [item['count'] for item in result_trained['forecast']] if 'model_info' in result_trained else None,
        '默认预测': [item['count'] for item in result_default['forecast']],
        'ARIMA': [item['count'] for item in result_default['arima_forecast']],
        'Holt-Winters': [item['count'] for item in result_default['hw_forecast']],
        '简单移动平均': [item['count'] for item in result_default['sma_forecast']]
    }
    
    # 准备日期索引
    dates = [datetime.strptime(item['date'], '%Y-%m-%d %H:%M:%S') for item in result_default['forecast']]
    
    # 绘制对比图
    plt.figure(figsize=(15, 8))
    
    # 绘制历史数据
    plt.plot(historical_data.index, historical_data['count'], label='历史数据', color='blue')
    
    # 绘制各种预测方法的结果
    colors = {
        '训练模型': 'black',
        '默认预测': 'red',
        'ARIMA': 'green',
        'Holt-Winters': 'purple',
        '简单移动平均': 'orange'
    }
    
    linestyles = {
        '训练模型': '-',
        '默认预测': '--',
        'ARIMA': ':',
        'Holt-Winters': '-.',
        '简单移动平均': (0, (3, 1, 1, 1))
    }
    
    for method, values in forecast_methods.items():
        if values:  # 确保有数据
            plt.plot(dates, values, label=method, color=colors.get(method, 'gray'), 
                     linestyle=linestyles.get(method, '-'))
    
    plt.title(f'{job_type} 岗位数量预测 - 不同方法对比')
    plt.xlabel('日期')
    plt.ylabel('岗位数量')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    
    # 保存图表
    filename = f"{job_type.replace('/', '_')}_prediction_methods_comparison.png"
    plt.savefig(filename)
    print(f"\n预测方法对比图已保存为 '{filename}'")

if __name__ == "__main__":
    test_model_loading()
    test_compare_methods() 