from .getPublicData import *
import pandas as pd
from django.db import connection
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder
import numpy as np


def getPageData():
    jobs = getAllJobs()
    typeData = []
    for i in jobs: typeData.append(i.type)
    return list(set(typeData)),list(educations.keys()), workExperience

def getSalaryPredictData(type,educational,workExperience,address):
    jobs = getAllJobs()

def predict(type, education, experience, workaddress):
    """
    基于随机森林算法的薪资预测函数
    
    参数:
    type: 职位类型
    education: 教育背景
    experience: 工作经验
    workaddress: 工作地点
    
    返回:
    float: 预测的月薪
    """
    try:
        # 使用Django的数据库连接
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM jobinfo")
            columns = [col[0] for col in cursor.description]
            data = pd.DataFrame(cursor.fetchall(), columns=columns)
        
        # 数据预处理
        data['salary'] = data['salary'].apply(lambda x: [int(i) for i in x.strip('[]').split(',')])
        data.drop_duplicates(subset='id', inplace=True)
        data.fillna(value=0, inplace=True)
        
        # 选择特征列
        features = ['type', 'educational', 'workExperience', 'address']
        
        # 提取特征和目标变量
        X = data[features]
        y = data['salary']
        
        # 使用独热编码对分类特征进行编码
        onehot_encoder = OneHotEncoder()
        X_encoded = onehot_encoder.fit_transform(X)
        
        # 将薪资区间转换为单个数字（取平均值）
        y_mean = y.apply(lambda x: (x[0] + x[1]) / 2)
        
        # 初始化随机森林回归模型
        rf_model = RandomForestRegressor(n_estimators=20, random_state=42)
        
        # 训练模型
        rf_model.fit(X_encoded, y_mean)
        
        # 准备新数据进行预测
        new_data = pd.DataFrame({
            'type': [type],
            'educational': [education],
            'workExperience': [experience],
            'address': [workaddress]
        })
        
        # 对新数据进行编码和预测
        new_data_encoded = onehot_encoder.transform(new_data)
        prediction = rf_model.predict(new_data_encoded)
        
        # 返回预测的月薪
        return float(prediction[0])
        
    except Exception as e:
        print(f"预测过程中出现错误: {str(e)}")
        return None
