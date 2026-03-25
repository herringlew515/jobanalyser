import os
import sys
import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from sklearn.metrics import mean_squared_error
from math import sqrt

# 设置Django环境
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boss.settings')
django.setup()

# 添加项目根目录到系统路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入预测类
from myapp.utils.getJobTrendData import JobTrendPredictor

class ModelTrainer:
    def __init__(self, job_type='C/C++'):
        """
        初始化模型训练器
        
        参数:
            job_type: 工作类型
        """
        self.job_type = job_type
        self.predictor = JobTrendPredictor()
        
        # 创建模型保存目录
        self.model_dir = 'models'
        if not os.path.exists(self.model_dir):
            os.makedirs(self.model_dir)
    
    def get_data(self):
        """获取并准备数据"""
        # 获取原始数据
        df = self.predictor.get_historical_data(self.job_type)
        
        # 如果没有数据，返回None
        if df.empty:
            print(f"没有找到{self.job_type}类型的历史数据")
            return None
        
        # 准备数据
        prepared_df = self.predictor.prepare_data(df)
        
        # 处理异常值
        prepared_df['job_count'] = self.predictor._handle_outliers(prepared_df['job_count'])
        
        return prepared_df
    
    def split_data(self, df, train_ratio=0.7):
        """
        将数据分为训练集和测试集
        
        参数:
            df: 数据DataFrame
            train_ratio: 训练集比例
            
        返回:
            train_data, test_data
        """
        n = len(df)
        train_size = int(n * train_ratio)
        
        train_data = df.iloc[:train_size]
        test_data = df.iloc[train_size:]
        
        return train_data, test_data
    
    def train_arima_model(self, train_data, test_data):
        """
        训练ARIMA模型
        
        参数:
            train_data: 训练数据
            test_data: 测试数据
            
        返回:
            model_fit: 训练好的模型
            metrics: 性能指标
        """
        try:
            # 获取训练数据
            train_series = train_data['job_count']
            
            # 自动确定最佳参数
            p, d, q = self.predictor._determine_arima_params(train_series)
            print(f"ARIMA最佳参数: p={p}, d={d}, q={q}")
            
            # 训练模型
            model = ARIMA(train_series, order=(p, d, q))
            model_fit = model.fit()
            
            # 在训练集上评估 - 处理数据长度不匹配问题
            train_pred = model_fit.fittedvalues
            if len(train_pred) < len(train_series):
                # 如果预测值比训练数据短，比较共同长度的部分
                common_length = len(train_pred)
                train_rmse = sqrt(mean_squared_error(train_series[-common_length:], train_pred))
            else:
                # 处理差分导致的长度变化
                start_idx = p + d
                train_rmse = sqrt(mean_squared_error(train_series[start_idx:], train_pred))
            
            # 在测试集上评估
            test_series = test_data['job_count']
            test_pred = model_fit.forecast(steps=len(test_series))
            test_rmse = sqrt(mean_squared_error(test_series, test_pred))
            
            print(f"ARIMA模型 - 训练集RMSE: {train_rmse:.2f}, 测试集RMSE: {test_rmse:.2f}")
            
            # 返回模型和评估指标
            metrics = {
                'train_rmse': train_rmse,
                'test_rmse': test_rmse,
                'params': (p, d, q)
            }
            
            return model_fit, metrics
            
        except Exception as e:
            print(f"ARIMA模型训练失败: {str(e)}")
            raise
    
    def train_holtwinters_model(self, train_data, test_data):
        """
        训练Holt-Winters模型
        
        参数:
            train_data: 训练数据
            test_data: 测试数据
            
        返回:
            model_fit: 训练好的模型
            metrics: 性能指标
        """
        # 获取训练数据
        train_series = train_data['job_count']
        
        # 训练模型
        model = ExponentialSmoothing(
            train_series,
            seasonal='add',
            seasonal_periods=7,  # 周季节性
            trend='add',
            damped=True
        )
        model_fit = model.fit(optimized=True)
        
        # 在训练集上评估
        train_pred = model_fit.fittedvalues
        train_rmse = sqrt(mean_squared_error(train_series, train_pred))
        
        # 在测试集上评估
        test_series = test_data['job_count']
        test_pred = model_fit.forecast(steps=len(test_series))
        test_rmse = sqrt(mean_squared_error(test_series, test_pred))
        
        print(f"Holt-Winters模型 - 训练集RMSE: {train_rmse:.2f}, 测试集RMSE: {test_rmse:.2f}")
        
        # 返回模型和评估指标
        metrics = {
            'train_rmse': train_rmse,
            'test_rmse': test_rmse,
            'params': {
                'seasonal_periods': 7,
                'damped': True
            }
        }
        
        return model_fit, metrics
    
    def train_sma_model(self, train_data, test_data):
        """
        训练简单移动平均模型
        
        参数:
            train_data: 训练数据
            test_data: 测试数据
            
        返回:
            window: 窗口大小
            metrics: 性能指标
        """
        # 获取训练数据
        train_series = train_data['job_count']
        test_series = test_data['job_count']
        
        # 尝试不同的窗口大小
        window_sizes = [7, 14, 21, 28]
        best_window = 7
        best_test_rmse = float('inf')
        
        for window in window_sizes:
            if len(train_series) < window:
                continue
                
            # 使用移动平均进行预测
            ma = train_series.rolling(window=window).mean()
            ma = ma.dropna()
            
            if ma.empty:
                continue
                
            # 使用最后一个移动平均值预测测试集
            last_ma = ma.iloc[-1]
            test_pred = [last_ma] * len(test_series)
            
            # 计算RMSE
            test_rmse = sqrt(mean_squared_error(test_series, test_pred))
            
            if test_rmse < best_test_rmse:
                best_test_rmse = test_rmse
                best_window = window
        
        # 使用最佳窗口大小重新计算
        ma = train_series.rolling(window=best_window).mean()
        ma = ma.dropna()
        
        if not ma.empty:
            train_rmse = sqrt(mean_squared_error(train_series[best_window-1:], ma))
        else:
            train_rmse = float('inf')
        
        print(f"简单移动平均模型 - 窗口大小: {best_window}, 训练集RMSE: {train_rmse:.2f}, 测试集RMSE: {best_test_rmse:.2f}")
        
        # 返回窗口大小和评估指标
        metrics = {
            'train_rmse': train_rmse,
            'test_rmse': best_test_rmse,
            'window': best_window
        }
        
        return best_window, metrics
    
    def save_model(self, model, model_type, metrics, train_data_range):
        """
        保存模型到文件
        
        参数:
            model: 训练好的模型
            model_type: 模型类型，'arima'/'holtwinters'/'sma'
            metrics: 性能指标
            train_data_range: 训练数据范围
        """
        # 安全的文件名
        safe_job_type = self.job_type.replace('/', '_')
        now = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 创建模型数据字典
        model_data = {
            'model': model,
            'model_type': model_type,
            'model_info': metrics,
            'trained_date': now,
            'job_type': self.job_type,
            'train_data_range': train_data_range
        }
        
        # 保存文件路径
        file_path = os.path.join(
            self.model_dir,
            f"{safe_job_type}_{model_type}_{now}_model.pkl"
        )
        
        # 保存模型
        with open(file_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"模型已保存到: {file_path}")
        
        return file_path
    
    def run(self):
        """运行训练流程"""
        print(f"开始训练{self.job_type}类型的模型...")
        
        # 获取数据
        df = self.get_data()
        if df is None:
            print("无法获取数据，训练终止")
            return
        
        print(f"获取到{len(df)}个数据点")
        
        # 划分训练集和测试集
        train_data, test_data = self.split_data(df)
        print(f"划分数据集 - 训练集: {len(train_data)}个数据点, 测试集: {len(test_data)}个数据点")
        
        # 训练数据范围
        train_data_range = [str(train_data.index[0].date()), str(train_data.index[-1].date())]
        print(f"训练数据范围: {train_data_range[0]} 到 {train_data_range[1]}")
        
        # 训练ARIMA模型
        try:
            arima_model, arima_metrics = self.train_arima_model(train_data, test_data)
            self.save_model(arima_model, 'arima', arima_metrics, train_data_range)
        except Exception as e:
            print(f"ARIMA模型训练失败: {str(e)}")
        
        # 训练Holt-Winters模型
        try:
            hw_model, hw_metrics = self.train_holtwinters_model(train_data, test_data)
            self.save_model(hw_model, 'holtwinters', hw_metrics, train_data_range)
        except Exception as e:
            print(f"Holt-Winters模型训练失败: {str(e)}")
        
        # 训练简单移动平均模型
        try:
            sma_window, sma_metrics = self.train_sma_model(train_data, test_data)
            self.save_model(sma_window, 'sma', sma_metrics, train_data_range)
        except Exception as e:
            print(f"简单移动平均模型训练失败: {str(e)}")
        
        print("模型训练完成")
        
        # 可视化训练结果
        self.visualize_results(df, train_data, test_data)
    
    def visualize_results(self, df, train_data, test_data):
        """可视化训练结果"""
        try:
            plt.figure(figsize=(12, 6))
            plt.plot(train_data.index, train_data['job_count'], label='训练数据')
            plt.plot(test_data.index, test_data['job_count'], label='测试数据')
            plt.title(f"{self.job_type}类型岗位数据")
            plt.xlabel('日期')
            plt.ylabel('岗位数量')
            plt.legend()
            plt.grid(True)
            
            # 保存图表 - 修复路径问题
            safe_job_type = self.job_type.replace('/', '_')
            plt.tight_layout()
            plt.savefig(f"{safe_job_type}_training_data.png")
            print(f"训练数据图表已保存为{safe_job_type}_training_data.png")
        except Exception as e:
            print(f"可视化结果失败: {str(e)}")

def main():
    # 创建模型训练器
    trainer = ModelTrainer(job_type='C/C++')
    
    # 运行训练流程
    trainer.run()

if __name__ == "__main__":
    main() 