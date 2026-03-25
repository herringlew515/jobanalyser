#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
前程无忧爬虫启动脚本
用于爬取前程无忧网站的职位信息并保存到数据库
"""

import os
import sys
import time
import argparse

# 添加项目根目录到路径，确保能够导入项目模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入爬虫类
from spiderMain2 import Job51Spider, clear_jobinfo_table

def main():
    """主函数，解析命令行参数并启动爬虫"""
    
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='前程无忧职位信息爬虫')
    
    # 添加命令行参数
    parser.add_argument('--keyword', type=str, default='Java', help='搜索关键词，默认为Java')
    parser.add_argument('--start_page', type=int, default=1, help='起始页码，默认为1')
    parser.add_argument('--end_page', type=int, default=5, help='结束页码，默认为5')
    parser.add_argument('--clear_db', action='store_true', help='是否清空数据库中的旧数据')
    parser.add_argument('--only_test', action='store_true', help='仅测试爬虫，不保存数据到数据库')
    
    # 解析命令行参数
    args = parser.parse_args()
    
    print(f"爬取前程无忧职位信息：")
    print(f"关键词: {args.keyword}")
    print(f"页码范围: {args.start_page} - {args.end_page}")
    
    # 清空数据库
    if args.clear_db:
        print("清空数据库中的旧数据...")
        clear_jobinfo_table()
    
    # 创建爬虫实例
    spider = Job51Spider(args.keyword, args.start_page)
    
    # 初始化CSV文件
    spider.init()
    
    # 记录开始时间
    start_time = time.time()
    
    # 启动爬虫
    print(f"开始爬取前程无忧职位信息...")
    spider.main(args.end_page)
    
    # 计算爬取耗时
    crawl_time = time.time() - start_time
    print(f"爬取完成，耗时: {crawl_time:.2f}秒")
    
    # 保存到数据库
    if not args.only_test:
        print("开始保存数据到数据库...")
        count = spider.save_to_sql()
        print(f"成功保存 {count} 条职位信息到数据库")
    else:
        print("测试模式，不保存数据到数据库")
    
    # 计算总耗时
    total_time = time.time() - start_time
    print(f"任务完成，总耗时: {total_time:.2f}秒")

if __name__ == '__main__':
    main() 