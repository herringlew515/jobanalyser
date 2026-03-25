#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
import django
import json
from bs4 import BeautifulSoup

# 添加项目根目录到Python路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(BASE_DIR)

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boss.settings')
django.setup()

# 导入爬虫模块
from myapp.utils.crawler import Job51Crawler

def test_html_parse():
    """测试解析前程无忧HTML片段的能力"""
    print("开始测试HTML解析功能...")
    
    # 示例HTML片段
    html_sample = """<div data-v-7ba6044f="" sensorsname="JobShortExposure" sensorsdata="{&quot;jobId&quot;:&quot;159824530&quot;,&quot;jobTitle&quot;:&quot;DevOps (昆山）&quot;,&quot;jobType&quot;:&quot;19&quot;,&quot;funcType&quot;:&quot;0124&quot;,&quot;jobSalary&quot;:&quot;1.4-1.7万·13薪&quot;,&quot;jobArea&quot;:&quot;昆山&quot;,&quot;jobYear&quot;:&quot;4年及以上&quot;,&quot;jobDegree&quot;:&quot;本科&quot;,&quot;companyId&quot;:&quot;3080446&quot;,&quot;jobTime&quot;:&quot;2025-04-30 10:03:16&quot;,&quot;jobSource&quot;:&quot;网才&quot;,&quot;isPromote&quot;:&quot;否&quot;,&quot;advId&quot;:&quot;1124276743715418113&quot;,&quot;jobLabel&quot;:&quot;&quot;,&quot;pageCode&quot;:&quot;sou|sou|soulb&quot;,&quot;shortPageCode&quot;:&quot;sou|sou|soulb&quot;,&quot;requestId&quot;:&quot;5ae77baa796ad670b11b254e92072c92&quot;,&quot;searchType&quot;:&quot;2&quot;,&quot;keyword&quot;:&quot;Python&quot;,&quot;keywordType&quot;:&quot;&quot;,&quot;pageNum&quot;:1,&quot;jobRank&quot;:0,&quot;exrInfo&quot;:&quot;{\&quot;isHrLabel\&quot;:\&quot;是\&quot;}&quot;,&quot;exrInfo02&quot;:&quot;{\&quot;retrieverName\&quot;:\&quot;Rec_FlowPacket\&quot;,\&quot;referJobId\&quot;:\&quot;\&quot;,\&quot;intentions\&quot;:\&quot;\&quot;,\&quot;adExtendFunc\&quot;:\&quot;\&quot;,\&quot;adExtendCity\&quot;:\&quot;\&quot;,\&quot;workFuncMixedLabelResultExrInfo\&quot;:\&quot;\&quot;}&quot;}" class="joblist-item-job sensors_exposure"><!----><div data-v-7ba6044f="" class="ick"></div><div data-v-7ba6044f="" class="joblist-item-top"><span data-v-7ba6044f="" title="DevOps (昆山）" class="jname text-cut">DevOps (昆山）</span><span data-v-7ba6044f="" class="sal shrink-0">1.4-1.7万·13薪</span></div><div data-v-7ba6044f="" class="joblist-item-mid"><div data-v-7ba6044f="" class="tags"><div data-v-7ba6044f="" title="五险一金"><div data-v-7ba6044f="" class="tag">五险一金</div></div><div data-v-7ba6044f="" title="定期体检"><div data-v-7ba6044f="" class="tag">定期体检</div></div><div data-v-7ba6044f="" title="专业培训"><div data-v-7ba6044f="" class="tag">专业培训</div></div></div></div><div data-v-7ba6044f="" class="joblist-item-bot"><div data-v-7ba6044f="" class="bl"><img data-v-7ba6044f="" src="https://img01.51jobcdn.com/fansImg/CompLogo/4/3081/3080446/511198517391978803546_300.png?1705567187495" class="comlogo"><a data-v-7ba6044f="" href="https://jobs.51job.com/all/coVTBXM1I5U21WN1A3AmE.html" target="_blank" title="AMARIS摩芮思科技咨询（上海）有限公司" class="cname text-cut"> AMARIS摩芮思科技咨询（上海）有限公司 </a><span data-v-7ba6044f="" class="dc text-cut">专业服务(咨询、人力资源、财会)</span><span data-v-7ba6044f="" class="dc shrink-0">外资（欧美）</span><span data-v-7ba6044f="" class="dc shrink-0">5000-10000人</span><div data-v-a310d6de="" data-v-7ba6044f="" class="chat"><div data-v-a310d6de="" class="chat-img"></div><span data-v-a310d6de="">立即沟通</span><div data-v-a310d6de="" class="chat-detail"><div data-v-a310d6de="" class="detail-wrapper"><img data-v-a310d6de="" src="https://js.51jobcdn.com/we/static/img/hr_arrow.5b9d1ab3.svg" class="arrow"><img data-v-a310d6de="" alt="" class="hr-logo"><div data-v-a310d6de="" class="info-wrapper"><div data-v-a310d6de="" class="hr-name"></div><div data-v-a310d6de="" class="info-sub-wrapper"><div data-v-a310d6de="" class="hr-position"></div><!----></div><!----></div><div data-v-a310d6de="" class="qrcode-wrapper"><div data-v-a310d6de="" class="qrcode"><img data-v-a310d6de="" src="https://img01.51jobcdn.com/we/images/logo.png" alt="" class="logo"></div><div data-v-a310d6de="" class="qrcode-tip">微信扫码与HR沟通</div></div></div></div></div><!----><span data-v-7ba6044f="" class="tip shrink-0">简历处理快</span></div><div data-v-7ba6044f="" class="br"><div data-v-7ba6044f="" class="area"><div data-v-7ba6044f="" class="shrink-0">昆山</div><!----><!----></div><!----><button data-v-7ba6044f="" track-type="searchTrackButtonClick" event-type="99" trace-name="申请职位-职位下" class="btn apply"> 立即投递 </button></div></div></div>"""
    
    # 解析HTML
    soup = BeautifulSoup(html_sample, 'html.parser')
    job_element = soup
    
    # 创建爬虫实例
    crawler = Job51Crawler()
    
    # 提取职位信息
    job_data = crawler._extract_job_info(job_element, "Python")
    
    if job_data:
        # 显示提取的数据字段和值
        field_names = [
            "职位标题", "工作地点", "职位类型", "学历要求", "工作经验", 
            "工作标签", "薪资", "薪资月份", "公司福利", "HR职位", 
            "HR姓名", "是否实习", "公司名称", "公司Logo", "公司性质", 
            "融资状态", "公司规模", "职位详情URL", "公司URL", "区域"
        ]
        
        print("\n" + "="*80)
        print("提取的职位信息:")
        print("="*80)
        
        for i, field in enumerate(field_names):
            if i < len(job_data):
                value = job_data[i]
                # 过长的值进行截断显示
                if isinstance(value, str) and len(value) > 60:
                    value = value[:57] + "..."
                print(f"{field:<15}: {value}")
            else:
                print(f"{field:<15}: <未提取>")
                
        # 检查关键字段是否正确提取
        print("\n" + "="*80)
        print("关键字段验证:")
        print("="*80)
        
        # 从sensorsdata属性获取原始数据进行比对
        sensors_attr = job_element.get('sensorsdata')
        if sensors_attr:
            sensors_data = json.loads(sensors_attr.replace('&quot;', '"'))
            print(f"原始sensorsdata数据:")
            for key, value in sensors_data.items():
                if len(str(value)) > 60:
                    value = str(value)[:57] + "..."
                print(f"  {key:<15}: {value}")
            
            # 验证关键字段
            print("\n关键字段比对:")
            if job_data[0] == sensors_data.get('jobTitle'):
                print("✓ 职位标题匹配")
            else:
                print(f"✗ 职位标题不匹配: 提取={job_data[0]}, 原始={sensors_data.get('jobTitle')}")
                
            if job_data[1] == sensors_data.get('jobArea'):
                print("✓ 工作地点匹配")
            else:
                print(f"✗ 工作地点不匹配: 提取={job_data[1]}, 原始={sensors_data.get('jobArea')}")
                
            if job_data[3] == sensors_data.get('jobDegree'):
                print("✓ 学历要求匹配")
            else:
                print(f"✗ 学历要求不匹配: 提取={job_data[3]}, 原始={sensors_data.get('jobDegree')}")
                
            if job_data[4] == sensors_data.get('jobYear'):
                print("✓ 工作经验匹配")
            else:
                print(f"✗ 工作经验不匹配: 提取={job_data[4]}, 原始={sensors_data.get('jobYear')}")
            
            # 薪资验证
            salary_text = sensors_data.get('jobSalary', '')
            print(f"\n测试薪资解析: {salary_text}")
            
            # 使用我们修复后的薪资解析逻辑
            try:
                salary = [0, 0]  # 默认值
                salary_month = "12薪"  # 默认值
                
                if "万" in salary_text and "·" in salary_text:
                    # 例如：1.4-1.7万·13薪
                    parts = salary_text.split('·')
                    salary_range = parts[0].replace('万', '')
                    if "-" in salary_range:
                        low, high = map(lambda x: float(x), salary_range.split("-"))
                        salary = [int(low * 10000), int(high * 10000)]
                    else:
                        salary_value = float(salary_range)
                        salary = [int(salary_value * 10000), int(salary_value * 10000)]
                    
                    # 提取薪资月份
                    salary_month = parts[1] if len(parts) > 1 else "12薪"
                # 处理混合单位格式，如"8千-1.2万"
                elif "千" in salary_text and "万" in salary_text:
                    if "-" in salary_text:
                        parts = salary_text.replace("千", "").replace("万", "").split("-")
                        low = float(parts[0]) * 1000  # 千
                        high = float(parts[1]) * 10000  # 万
                        salary = [int(low), int(high)]
                    else:
                        salary = [0, 0]  # 无法解析的情况
                elif "千" in salary_text:
                    # 处理"X千"或"X-X千"格式
                    salary_range = salary_text.replace("千/月", "").replace("千", "")
                    
                    if "-" in salary_range:
                        low, high = map(lambda x: float(x), salary_range.split("-"))
                        salary = [int(low * 1000), int(high * 1000)]
                    else:
                        try:
                            salary_value = float(salary_range)
                            salary = [int(salary_value * 1000), int(salary_value * 1000)]
                        except:
                            salary = [0, 0]
                elif "万" in salary_text:
                    # 年薪（万/年）或万/月
                    if "-" in salary_text:
                        low, high = map(lambda x: float(x), salary_text.replace("万/年", "").replace("万", "").split("-"))
                        salary = [int(low * 10000), int(high * 10000)]
                    else:
                        salary_value = float(salary_text.replace("万/年", "").replace("万", ""))
                        salary = [int(salary_value * 10000), int(salary_value * 10000)]
                else:
                    # 其他情况(面议等)
                    salary = [0, 0]
                    salary_month = "0薪"
                
                print(f"薪资解析结果: 薪资范围={salary}, 薪资月份={salary_month}")
                
                # 验证提取的薪资是否正确
                expected_salary_str = str(salary)
                if expected_salary_str == job_data[6]:
                    print("✓ 薪资匹配")
                else:
                    print(f"✗ 薪资不匹配: 提取={job_data[6]}, 期望={expected_salary_str}")
                
                # 薪资月份验证
                if salary_month == job_data[7]:
                    print("✓ 薪资月份匹配")
                else:
                    print(f"✗ 薪资月份不匹配: 提取={job_data[7]}, 期望={salary_month}")
                
            except Exception as e:
                print(f"薪资解析测试出错: {str(e)}")
        else:
            print("无法从HTML中提取sensorsdata属性")
    else:
        print("无法提取职位信息!")
    
    print("\n测试完成!")

# 测试特定薪资格式
def test_salary_parsing():
    """测试各种薪资格式的解析"""
    test_cases = [
        "1.4-1.7万·13薪",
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
    
    crawler = Job51Crawler()
    
    for test_case in test_cases:
        print(f"\n解析薪资: {test_case}")
        
        # 创建模拟的职位元素
        mock_html = f'<div sensorsdata="{{&quot;jobSalary&quot;:&quot;{test_case}&quot;}}"></div>'
        mock_soup = BeautifulSoup(mock_html, 'html.parser')
        
        # 提取职位信息
        job_data = crawler._extract_job_info(mock_soup, "测试")
        
        if job_data:
            salary = job_data[6]
            salary_month = job_data[7]
            print(f"解析结果: 薪资范围={salary}, 薪资月份={salary_month}")
        else:
            print("解析失败")
        print("-"*40)

if __name__ == '__main__':
    print("开始测试前程无忧HTML解析...")
    test_html_parse()
    print("\n开始测试薪资解析...")
    test_salary_parsing()
    print("测试完成!") 