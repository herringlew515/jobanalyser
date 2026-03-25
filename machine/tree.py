import pandas as pd
from django.db import connection
# 随机森林回归模型
from sklearn.ensemble import RandomForestRegressor
# 拆分数据集（训练集和测试集）
from sklearn.model_selection import train_test_split
# 特征编码（独热编码）
from sklearn.preprocessing import OneHotEncoder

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
features = ['address', 'educational', 'type', 'workExperience']

# 提取特征和目标变量
X = data[features]
y = data['salary']

# 使用独热编码对分类特征进行编码
onehot_encoder = OneHotEncoder()
X_encoded = onehot_encoder.fit_transform(X)

# 将薪资区间转换为单个数字
y_mean = y.apply(lambda x: (x[0] + x[1]) / 2)

# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(X_encoded, y_mean, test_size=0.2, random_state=42)

# 初始化随机森林回归模型
rf_model = RandomForestRegressor(n_estimators=20)

# 训练模型
rf_model.fit(X_train, y_train)

# 获取新数据并进行预测
new_data = pd.DataFrame({'address': ['上海'], 'educational': ['大专'], 'type': ['PHP'], 'workExperience': ['3-5年']})
new_data_encoded = onehot_encoder.transform(new_data)
prediction = rf_model.predict(new_data_encoded)
print(f"=== 预测结果 ===\n"
      f"职位信息: {new_data.to_dict(orient='records')[0]}\n"
      f"预测薪资: {prediction[0]:.2f} 元/月")
