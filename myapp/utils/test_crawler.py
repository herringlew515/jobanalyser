#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
import django
import time

# 添加项目根目录到Python路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(BASE_DIR)

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boss.settings')
django.setup()

# 导入爬虫模块
from myapp.utils.crawler import Job51Crawler, build_crawl_url, crawl_website

def test_51job_crawler():
    """测试前程无忧爬虫功能"""
    # 初始化爬虫
    crawler = Job51Crawler()
    
    # 测试不同关键词
    keywords = ['Python', 'Java', '数据分析']
    
    for keyword in keywords:
        print(f"\n{'='*80}")
        print(f"测试关键词: {keyword}")
        print(f"{'='*80}")
        
        # 构建URL
        url = build_crawl_url('51job', keyword)
        print(f"爬取URL: {url}")
        
        # 爬取一页数据进行测试
        try:
            print(f"开始爬取前程无忧关键词 '{keyword}' 的职位数据...")
            jobs = crawler.crawl_jobs(url, page_count=1)
            print(f"爬取到 {len(jobs)} 条职位数据")
            
            if jobs:
                # 显示部分职位信息
                print("\n前3条职位数据预览:")
                field_names = [
                    "职位标题", "工作地点", "职位类型", "学历要求", "工作经验"
                ]
                
                for i, job in enumerate(jobs[:3]):
                    print(f"\n职位 #{i+1}:")
                    for j, field in enumerate(field_names):
                        if j < len(job):
                            print(f"  {field:<15}: {job[j]}")
                
                # 显示统计信息
                title_counts = {}
                for job in jobs:
                    if job[0] in title_counts:
                        title_counts[job[0]] += 1
                    else:
                        title_counts[job[0]] = 1
                        
                print("\n职位标题统计:")
                for title, count in list(title_counts.items())[:5]:
                    print(f"  {title}: {count}条")
                    
                # 薪资范围统计
                salary_ranges = {
                    '0-5k': 0,
                    '5k-10k': 0,
                    '10k-15k': 0,
                    '15k-20k': 0,
                    '20k+': 0
                }
                
                for job in jobs:
                    try:
                        salary = eval(job[6])  # 注意：使用eval可能有安全风险，仅用于演示
                        avg_salary = sum(salary) / len(salary)
                        if avg_salary < 5000:
                            salary_ranges['0-5k'] += 1
                        elif avg_salary < 10000:
                            salary_ranges['5k-10k'] += 1
                        elif avg_salary < 15000:
                            salary_ranges['10k-15k'] += 1
                        elif avg_salary < 20000:
                            salary_ranges['15k-20k'] += 1
                        else:
                            salary_ranges['20k+'] += 1
                    except:
                        continue
                
                print("\n薪资范围统计:")
                for range_name, count in salary_ranges.items():
                    print(f"  {range_name}: {count}条")
                    
            else:
                print("没有找到任何职位数据")
                
        except Exception as e:
            print(f"测试爬虫时出错: {str(e)}")
            import traceback
            traceback.print_exc()
        
        # 暂停一下，避免请求过快
        time.sleep(5)

def test_crawl_website_function():
    """测试完整的爬取函数"""
    print("\n" + "="*80)
    print("测试crawl_website函数 (不保存到数据库)")
    print("="*80)
    
    # 测试crawl_website函数，但不保存数据库
    keyword = "Python"
    website = "51job"
    
    try:
        # 备份原函数
        original_save_to_database = Job51Crawler.save_to_database
        
        # 替换为不保存数据库的版本
        def mock_save_to_database(self):
            print("模拟保存到数据库 (实际不保存)")
            # 读取CSV文件获取数据数量
            import pandas as pd
            try:
                df = pd.read_csv('./temp.csv')
                return len(df)
            except:
                return 0
                
        # 临时替换函数
        Job51Crawler.save_to_database = mock_save_to_database
        
        # 执行爬取
        print(f"开始使用crawl_website爬取 {website} 上的 '{keyword}' 关键词...")
        result = crawl_website(keyword, website)
        print(f"爬取结果: {result}")
        
        # 恢复原函数
        Job51Crawler.save_to_database = original_save_to_database
        
    except Exception as e:
        print(f"测试crawl_website函数时出错: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    print("开始测试前程无忧爬虫功能...")
    
    # 测试爬虫基本功能
    try:
        test_51job_crawler()
    except Exception as e:
        print(f"测试爬虫功能出错: {str(e)}")
        import traceback
        traceback.print_exc()
    
    # 测试完整爬取函数
    try:
        test_crawl_website_function()
    except Exception as e:
        print(f"测试完整爬取函数出错: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print("\n所有测试完成!") 