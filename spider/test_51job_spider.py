import os
import sys
import time
import random
import json
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from fake_useragent import UserAgent

# 添加项目根目录到路径，确保能够导入项目模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入爬虫类
from spiderMain2 import Job51Spider

def test_extract_job_info():
    """测试职位信息提取函数的功能"""
    # 简化的HTML示例
    html_sample = """
    <div data-v-7ba6044f="" sensorsname="JobShortExposure" sensorsdata="{&quot;jobId&quot;:&quot;159824530&quot;,&quot;jobTitle&quot;:&quot;Java开发工程师&quot;,&quot;jobType&quot;:&quot;19&quot;,&quot;funcType&quot;:&quot;0124&quot;,&quot;jobSalary&quot;:&quot;1.2-1.6万&middot;15薪&quot;,&quot;jobDegree&quot;:&quot;本科&quot;,&quot;jobYear&quot;:&quot;3-5年&quot;,&quot;jobComp&quot;:&quot;旷世科技有限公司&quot;,&quot;jobArea&quot;:&quot;上海-徐汇区&quot;,&quot;companyId&quot;:&quot;1234567&quot;}">
        <span class="jname">Java开发工程师</span>
        <div class="area">上海-徐汇区</div>
        <div class="tags">
            <div class="tag">分布式</div>
            <div class="tag">微服务</div>
            <div class="tag">Spring Boot</div>
        </div>
        <p class="e_salary">1.2-1.6万·15薪</p>
        <a class="cname" href="https://jobs.51job.com/company/12345">旷世科技有限公司</a>
        <img class="comlogo" src="https://img.51job.com/logo.png">
        <span class="dc">民营企业</span>
        <span class="dc">已上市</span>
        <span class="dc">500-1000人</span>
    </div>
    """
    
    # 解析HTML
    job_soup = BeautifulSoup(html_sample, 'html.parser')
    
    # 创建一个临时的爬虫实例
    spider = Job51Spider('Java', 1)
    
    # 测试提取职位信息
    job_data = spider._extract_job_info(job_soup)
    
    # 打印提取出的数据
    if job_data:
        print("\n提取的职位信息:")
        field_names = [
            "职位标题", "工作地点", "职位类型", "学历要求", "工作经验", "工作标签", 
            "薪资", "薪资月份", "公司标签", "HR职位", "HR姓名", "是否实习", 
            "公司名称", "公司logo", "公司性质", "融资状态", "公司规模", 
            "职位详情链接", "公司链接", "区域"
        ]
        
        for i, field in enumerate(field_names):
            if i < len(job_data):
                print(f"{field}: {job_data[i]}")
            else:
                print(f"{field}: 未提取")
    else:
        print("提取职位信息失败！")

def test_spider_browser():
    """测试爬虫浏览器启动和页面加载"""
    try:
        print("测试爬虫浏览器启动...")
        spider = Job51Spider('Java', 1)
        browser = spider.start_browser()
        
        if browser:
            print("浏览器启动成功!")
            
            # 测试访问前程无忧搜索页面
            url = spider.spider_url.format('Java', 1)
            print(f"尝试访问URL: {url}")
            browser.get(url)
            
            # 等待页面加载
            time.sleep(5)
            
            # 检查职位列表是否加载成功
            try:
                WebDriverWait(browser, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'div[sensorsname="JobShortExposure"]'))
                )
                job_elements = browser.find_elements(By.CSS_SELECTOR, 'div[sensorsname="JobShortExposure"]')
                print(f"找到 {len(job_elements)} 个职位项")
                
                if job_elements:
                    # 获取第一个职位的HTML
                    job_html = job_elements[0].get_attribute('outerHTML')
                    # 保存到debug文件
                    with open('debug_51job.html', 'w', encoding='utf8') as f:
                        f.write(job_html)
                    print("第一个职位的HTML已保存到debug_51job.html")
                
                # 测试成功
                print("页面加载测试成功!")
            except Exception as e:
                print(f"等待职位列表超时: {str(e)}")
            
            # 关闭浏览器
            browser.quit()
            
    except Exception as e:
        print(f"测试失败: {str(e)}")

if __name__ == "__main__":
    # 运行测试
    print("=== 测试职位信息提取功能 ===")
    test_extract_job_info()
    
    print("\n=== 测试浏览器加载页面功能 ===")
    test_spider_browser() 