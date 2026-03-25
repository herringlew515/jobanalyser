import json
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from statsmodels.tsa.arima.model import ARIMA
from prophet import Prophet

def create_sample_data(job_type="C/C++", periods=60):
    """创建模拟数据"""
    # 生成过去periods天的日期
    dates = pd.date_range(end=datetime.now(), periods=periods)
    
    # 创建基础数据（有一定趋势和周期性）
    base = 15  # 基础岗位数
    
    # 为不同岗位设置不同的趋势
    if job_type == "C/C++":
        trend = np.linspace(0, 8, periods)  # 上升趋势
    elif job_type == "Python":
        trend = np.linspace(5, 15, periods)  # 强上升趋势
    elif job_type == "Java":
        trend = np.linspace(10, 5, periods)  # 下降趋势
    else:
        trend = np.linspace(0, 3, periods)  # 微弱上升趋势
    
    # 周末效应（周六周日招聘减少）
    weekend_effect = [5 if d.weekday() < 5 else -5 for d in dates]
    
    # 月初招聘高峰
    monthly_effect = [3 if d.day < 10 else 0 for d in dates]
    
    # 添加随机噪声
    noise = np.random.normal(0, 3, periods)
    
    # 生成招聘数量
    job_counts = np.maximum(base + trend + weekend_effect + monthly_effect + noise, 1).astype(int)
    
    # 创建DataFrame
    df = pd.DataFrame({
        'ds': dates,
        'y': job_counts
    })
    
    print(f"已创建{periods}天的模拟{job_type}岗位数据")
    
    return df

def run_prophet_model(df, periods=30):
    """使用Prophet模型预测"""
    print("\n运行Prophet模型...")
    
    # 创建Prophet模型
    model = Prophet(
        changepoint_prior_scale=0.05,
        seasonality_prior_scale=10,
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False,
        seasonality_mode='multiplicative'
    )
    
    # 拟合模型
    model.fit(df)
    
    # 创建预测数据框
    future = model.make_future_dataframe(periods=periods)
    
    # 预测
    forecast = model.predict(future)
    
    # 提取结果
    last_date = df['ds'].max()
    historical_part = forecast[forecast['ds'] <= last_date][['ds', 'yhat']].rename(columns={'yhat': 'prophet_pred'})
    forecast_part = forecast[forecast['ds'] > last_date][['ds', 'yhat', 'yhat_lower', 'yhat_upper']]
    
    print(f"Prophet预测完成，预测未来{periods}天")
    
    return historical_part, forecast_part, model

def run_arima_model(df, periods=30):
    """使用ARIMA模型预测"""
    print("\n运行ARIMA模型...")
    
    # 准备数据
    ts = df['y'].values
    
    # 尝试不同的ARIMA参数
    best_aic = float('inf')
    best_order = (1, 1, 1)  # 默认参数
    
    # 尝试简单的网格搜索最佳参数
    try:
        for p in range(0, 3):
            for d in range(0, 2):
                for q in range(0, 3):
                    try:
                        model = ARIMA(ts, order=(p, d, q))
                        results = model.fit()
                        if results.aic < best_aic:
                            best_aic = results.aic
                            best_order = (p, d, q)
                    except:
                        continue
        
        print(f"最佳ARIMA参数: {best_order}, AIC: {best_aic:.2f}")
    except Exception as e:
        print(f"参数优化失败，使用默认参数: {str(e)}")
    
    # 使用最佳参数拟合模型
    try:
        final_model = ARIMA(ts, order=best_order)
        fitted_model = final_model.fit()
        
        # 生成历史拟合值
        fittedvalues = fitted_model.fittedvalues
        
        # 预测未来值
        forecast = fitted_model.forecast(steps=periods)
        
        # 将拟合值和预测值转换为DataFrame
        dates = df['ds'].values
        historical_dates = dates
        forecast_dates = [dates[-1] + timedelta(days=i+1) for i in range(periods)]
        
        historical_part = pd.DataFrame({
            'ds': historical_dates,
            'arima_pred': np.concatenate([[np.nan] * best_order[1], fittedvalues])[:len(historical_dates)]
        })
        
        forecast_part = pd.DataFrame({
            'ds': forecast_dates,
            'yhat': forecast,
            # 简化的置信区间（基于简单假设）
            'yhat_lower': [max(0, x - 2 * fitted_model.sigma2) for x in forecast],
            'yhat_upper': [x + 2 * fitted_model.sigma2 for x in forecast]
        })
        
        print(f"ARIMA预测完成，预测未来{periods}天")
        return historical_part, forecast_part, fitted_model
        
    except Exception as e:
        print(f"ARIMA模型拟合失败: {str(e)}")
        # 创建空DataFrame
        historical_part = pd.DataFrame({'ds': df['ds'], 'arima_pred': np.nan})
        forecast_part = pd.DataFrame({
            'ds': [df['ds'].iloc[-1] + timedelta(days=i+1) for i in range(periods)],
            'yhat': np.zeros(periods),
            'yhat_lower': np.zeros(periods),
            'yhat_upper': np.zeros(periods)
        })
        return historical_part, forecast_part, None

def plot_comparison(df, prophet_hist, prophet_forecast, arima_hist, arima_forecast, job_type, periods):
    """绘制模型比较图"""
    plt.figure(figsize=(14, 8))
    
    # 绘制原始数据
    plt.plot(df['ds'], df['y'], 'k-', label='实际数据')
    
    # 绘制Prophet历史拟合和预测
    plt.plot(prophet_hist['ds'], prophet_hist['prophet_pred'], 'b--', alpha=0.7, label='Prophet拟合')
    plt.plot(prophet_forecast['ds'], prophet_forecast['yhat'], 'b-', label='Prophet预测')
    plt.fill_between(
        prophet_forecast['ds'],
        prophet_forecast['yhat_lower'],
        prophet_forecast['yhat_upper'],
        color='blue', alpha=0.2
    )
    
    # 绘制ARIMA历史拟合和预测
    arima_hist_clean = arima_hist.dropna() 
    plt.plot(arima_hist_clean['ds'], arima_hist_clean['arima_pred'], 'r--', alpha=0.7, label='ARIMA拟合')
    plt.plot(arima_forecast['ds'], arima_forecast['yhat'], 'r-', label='ARIMA预测')
    plt.fill_between(
        arima_forecast['ds'],
        arima_forecast['yhat_lower'],
        arima_forecast['yhat_upper'],
        color='red', alpha=0.2
    )
    
    # 设置图表属性
    plt.title(f'{job_type} 岗位趋势预测比较 (未来{periods}天)')
    plt.xlabel('日期')
    plt.ylabel('岗位数量')
    plt.xticks(rotation=45)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.legend()
    
    # 保存图表 - 修复文件名
    safe_job_type = job_type.replace('/', '_').replace('\\', '_')
    output_file = f'{safe_job_type}_model_comparison.png'
    plt.savefig(output_file)
    print(f"\n比较图已保存为: {output_file}")
    
    return output_file

def calculate_metrics(df, prophet_hist, arima_hist):
    """计算模型性能指标"""
    metrics = {'Prophet': {}, 'ARIMA': {}}
    
    # 合并原始数据和预测结果
    merged_prophet = pd.merge(df, prophet_hist, on='ds', how='left')
    merged_arima = pd.merge(df, arima_hist, on='ds', how='left')
    
    # 删除缺失值
    prophet_data = merged_prophet.dropna()
    arima_data = merged_arima.dropna()
    
    if len(prophet_data) > 0:
        # 计算Prophet MSE和MAE
        mse = np.mean((prophet_data['y'] - prophet_data['prophet_pred'])**2)
        mae = np.mean(np.abs(prophet_data['y'] - prophet_data['prophet_pred']))
        metrics['Prophet']['MSE'] = mse
        metrics['Prophet']['MAE'] = mae
        metrics['Prophet']['数据点数'] = len(prophet_data)
    
    if len(arima_data) > 0:
        # 计算ARIMA MSE和MAE
        mse = np.mean((arima_data['y'] - arima_data['arima_pred'])**2)
        mae = np.mean(np.abs(arima_data['y'] - arima_data['arima_pred']))
        metrics['ARIMA']['MSE'] = mse
        metrics['ARIMA']['MAE'] = mae
        metrics['ARIMA']['数据点数'] = len(arima_data)
    
    return metrics

def plot_prophet_components(prophet_model, job_type, periods=30):
    """绘制Prophet模型的组件图"""
    fig = prophet_model.plot_components(prophet_model.predict(prophet_model.make_future_dataframe(periods=periods)))
    plt.tight_layout()
    # 修复文件名
    safe_job_type = job_type.replace('/', '_').replace('\\', '_')
    output_file = f"{safe_job_type}_prophet_components.png"
    plt.savefig(output_file)
    print(f"Prophet组件图已保存为: {output_file}")
    return output_file

if __name__ == "__main__":
    # 参数设置
    job_type = "C/C++"
    periods = 30  # 预测未来30天
    
    print(f"开始比较不同模型对{job_type}岗位趋势的预测能力...\n")
    
    # 获取数据
    df = create_sample_data(job_type, periods=100)  # 创建模拟数据
    
    # 运行Prophet模型
    prophet_hist, prophet_forecast, prophet_model = run_prophet_model(df, periods)
    
    # 运行ARIMA模型
    arima_hist, arima_forecast, arima_model = run_arima_model(df, periods)
    
    # 计算性能指标
    metrics = calculate_metrics(df, prophet_hist, arima_hist)
    
    # 输出性能指标
    print("\n模型性能比较:")
    for model, model_metrics in metrics.items():
        print(f"  {model}模型:")
        for metric_name, metric_value in model_metrics.items():
            if metric_name in ['MSE', 'MAE']:
                print(f"    {metric_name}: {metric_value:.4f}")
            else:
                print(f"    {metric_name}: {metric_value}")
    
    # 绘制比较图
    plot_comparison(df, prophet_hist, prophet_forecast, arima_hist, arima_forecast, job_type, periods)
    
    # 绘制Prophet组件分析图
    if prophet_model:
        plot_prophet_components(prophet_model, job_type, periods)
    
    # 分析趋势
    prophet_trend = prophet_forecast['yhat'].iloc[-1] - prophet_forecast['yhat'].iloc[0]
    arima_trend = arima_forecast['yhat'].iloc[-1] - arima_forecast['yhat'].iloc[0]
    
    print("\n趋势分析:")
    print(f"  Prophet预测的{periods}天趋势: {'上升' if prophet_trend > 0 else '下降'} ({prophet_trend:.2f})")
    print(f"  ARIMA预测的{periods}天趋势: {'上升' if arima_trend > 0 else '下降'} ({arima_trend:.2f})")
    
    # 保存预测结果
    result = {
        'job_type': job_type,
        'data_points': len(df),
        'prophet_forecast': prophet_forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].to_dict('records'),
        'arima_forecast': arima_forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].to_dict('records'),
        'metrics': metrics
    }
    
    # 修复文件名
    safe_job_type = job_type.replace('/', '_').replace('\\', '_')
    json_file = f"{safe_job_type}_prediction_comparison.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        # 将datetime转换为字符串
        result_str = json.dumps(result, ensure_ascii=False, default=str, indent=2)
        f.write(result_str)
    
    print(f"\nJSON比较结果已保存为: {json_file}")
    print("\n比较过程完成!") 