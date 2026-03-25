#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试前程无忧网站薪资解析逻辑
"""

import os
import sys
import django
import json

# 添加项目根目录到Python路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(BASE_DIR)

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boss.settings')
django.setup()

def parse_salary(salary_text):
    """
    解析薪资字符串，返回数值范围和薪资月份
    
    Args:
        salary_text: 薪资文本，如"1.2-1.5万·13薪"、"8千-1.2万"等
        
    Returns:
        tuple: (salary_range, salary_month)
    """
    salary = [0, 0]  # 默认值
    salary_month = "12薪"  # 默认值
    
    print(f"解析薪资: {salary_text}")
    
    try:
        # 处理"X万-X万·X薪"格式
        if "万" in salary_text and "·" in salary_text:
            parts = salary_text.split('·')
            salary_range = parts[0].replace('万', '')
            
            if "-" in salary_range:
                low, high = map(float, salary_range.split("-"))
                salary = [int(low * 10000), int(high * 10000)]
            else:
                salary_value = float(salary_range)
                salary = [int(salary_value * 10000), int(salary_value * 10000)]
            
            # 提取薪资月份
            salary_month = parts[1] if len(parts) > 1 else "12薪"
            
        # 处理混合单位格式，如"8千-1.2万"
        elif "千" in salary_text and "万" in salary_text:
            salary_range = salary_text.replace("千", "").replace("万", "")
            if "-" in salary_range:
                parts = salary_range.split("-")
                low = float(parts[0]) * 1000  # 千
                high = float(parts[1]) * 10000  # 万
                salary = [int(low), int(high)]
            
        # 处理"X千"或"X-X千"格式
        elif "千" in salary_text:
            salary_range = salary_text.replace("千/月", "").replace("千", "")
            
            if "-" in salary_range:
                low, high = map(float, salary_range.split("-"))
                salary = [int(low * 1000), int(high * 1000)]
            else:
                salary_value = float(salary_range)
                salary = [int(salary_value * 1000), int(salary_value * 1000)]
                
        # 处理纯"X万"或"X-X万"格式
        elif "万" in salary_text:
            salary_range = salary_text.replace("万/年", "").replace("万/月", "").replace("万", "")
            
            if "-" in salary_range:
                low, high = map(float, salary_range.split("-"))
                salary = [int(low * 10000), int(high * 10000)]
            else:
                salary_value = float(salary_range)
                salary = [int(salary_value * 10000), int(salary_value * 10000)]
                
        # 其他情况(面议等)
        else:
            salary = [0, 0]
            salary_month = "0薪"
            
        return salary, salary_month
        
    except Exception as e:
        print(f"解析薪资出错: {str(e)}")
        return [0, 0], "0薪"

def test_salary_parser():
    """测试薪资解析逻辑"""
    # 测试各种薪资格式
    test_cases = [
        "1.2-1.5万·13薪",
        "8千-1.2万",
        "8千-9千",
        "8千",
        "1.5-2万",
        "2万",
        "面议",
        "8千/月",
        "2.5万/月",
        "30-50万/年"
    ]
    
    print("\n" + "="*50)
    print("薪资解析测试")
    print("="*50)
    
    for test_case in test_cases:
        salary, salary_month = parse_salary(test_case)
        print(f"原始文本: {test_case}")
        print(f"解析结果: 薪资范围={salary}, 薪资月份={salary_month}")
        print("-"*30)
        
if __name__ == '__main__':
    print("开始测试薪资解析逻辑...")
    test_salary_parser()
    print("测试完成!") 