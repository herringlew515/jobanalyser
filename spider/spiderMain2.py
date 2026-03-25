import csv
import os
import shutil
import time
import random
import django
import pandas as pd
import json
import re
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from fake_useragent import UserAgent

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boss.settings')
django.setup()
from myapp.models import JobInfo

def clear_jobinfo_table():
    """清空 JobInfo 表数据"""
    from myapp.models import JobInfo
    JobInfo.objects.all().delete()
    print("JobInfo 表数据已清空！")

class Job51Spider(object):
    """
    前程无忧网站爬虫
    """
    def __init__(self, keyword, page):
        self.keyword = keyword  # 搜索关键字
        self.page = page  # 起始页码
        # 前程无忧搜索URL，searchType=2表示按关键词搜索全文
        self.spider_url = 'https://we.51job.com/pc/search?keyword={}&searchType=2&pageNum={}'
        
    def start_browser(self):
        """启动浏览器，配置WebDriver"""
        try:
            # 首先尝试使用当前目录的chromedriver
            chrome_driver_path = './chromedriver.exe'
            service = Service(chrome_driver_path)
            
            # 配置Chrome选项
            options = Options()
            # 使用随机User-Agent
            ua = UserAgent()
            user_agent = ua.random
            options.add_argument(f"user-agent={user_agent}")
            # 添加其他选项，提高稳定性
            options.add_argument('--disable-gpu')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            
            # 创建WebDriver实例
            browser = webdriver.Chrome(service=service, options=options)
            return browser
        except Exception as e:
            print(f"启动浏览器时出错: {str(e)}")
            # 尝试使用绝对路径
            try:
                current_dir = os.path.dirname(os.path.abspath(__file__))
                chrome_driver_path = os.path.join(current_dir, 'chromedriver.exe')
                service = Service(chrome_driver_path)
                options = Options()
                ua = UserAgent()
                user_agent = ua.random
                options.add_argument(f"user-agent={user_agent}")
                options.add_argument('--disable-gpu')
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                browser = webdriver.Chrome(service=service, options=options)
                return browser
            except Exception as e:
                print(f"再次尝试启动浏览器失败: {str(e)}")
                raise

    def main(self, end_page):
        """
        主爬取方法
        
        Args:
            end_page: 结束页码
        """
        browser = None
        try:
            # 启动浏览器
            browser = self.start_browser()
            
            # 爬取从指定页码到结束页码的数据
            for page_num in range(self.page, end_page + 1):
                print(f"正在爬取第 {page_num} 页")
                # 构建URL
                url = self.spider_url.format(self.keyword, page_num)
                print(f"访问URL: {url}")
                
                # 访问页面
                browser.get(url)
                # 等待页面加载
                time.sleep(5)
                
                # 等待职位列表加载
                try:
                    WebDriverWait(browser, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, 'div[sensorsname="JobShortExposure"]'))
                    )
                except Exception as e:
                    print(f"等待职位列表超时: {str(e)}")
                
                # 查找所有职位元素
                job_elements = browser.find_elements(By.CSS_SELECTOR, 'div[sensorsname="JobShortExposure"]')
                print(f"找到 {len(job_elements)} 个职位项")
                
                # 提取每个职位的信息
                for index, job_element in enumerate(job_elements):
                    try:
                        print(f"正在处理第 {index + 1} 个职位")
                        # 获取HTML并使用BeautifulSoup解析
                        job_html = job_element.get_attribute('outerHTML')
                        job_soup = BeautifulSoup(job_html, 'html.parser')
                        
                        # 提取职位信息
                        job_data = self._extract_job_info(job_soup)
                        if job_data:
                            # 保存到CSV
                            self.save_to_csv(job_data)
                    except Exception as e:
                        print(f"处理职位 {index + 1} 时出错: {str(e)}")
                        continue
                
                # 检查是否有下一页
                try:
                    next_btn = browser.find_element(By.CSS_SELECTOR, 'button.next-page')
                    if 'disabled' in next_btn.get_attribute('class'):
                        print("已到达最后一页")
                        break
                except:
                    print("无法检查下一页按钮，可能已到达最后一页")
                    
                # 页码加1
                self.page += 1
                
                # 添加延迟，避免请求过于频繁
                time.sleep(random.uniform(2, 5))
                
        except Exception as e:
            print(f"爬取过程中发生错误: {str(e)}")
        finally:
            # 关闭浏览器
            if browser:
                browser.quit()
    
    def _extract_job_info(self, job_element):
        """
        从BeautifulSoup解析的元素中提取职位信息
        
        Args:
            job_element: BeautifulSoup解析的职位元素
            
        Returns:
            包含职位信息的列表
        """
        try:
            job_data = []
            
            # 从sensorsdata属性中获取结构化数据
            sensors_data = {}
            try:
                sensors_attr = job_element.get('sensorsdata')
                if sensors_attr:
                    # 将HTML实体转换为普通字符
                    sensors_attr = sensors_attr.replace('&quot;', '"')
                    sensors_data = json.loads(sensors_attr)
                    print(f"成功解析sensorsdata: {sensors_data.get('jobTitle', '')}")
            except Exception as e:
                print(f"解析sensorsdata时出错: {str(e)}")
            
            # 职位标题
            title = sensors_data.get('jobTitle', '')
            if not title:
                title_element = job_element.select_one('span.jname')
                title = title_element.text.strip() if title_element else "未知职位"
            job_data.append(title)
            
            # 工作地点
            address = sensors_data.get('jobArea', '')
            if not address:
                address_element = job_element.select_one('div.area')
                if address_element:
                    address = address_element.text.strip()
                else:
                    # 尝试其他可能的选择器
                    address_element = job_element.select_one('div.joblist-item-bot div.area')
                    address = address_element.text.strip() if address_element else "未知地点"
            job_data.append(address)
            
            # 职位类型
            job_data.append(self.keyword)
            
            # 学历要求
            educational = sensors_data.get('jobDegree', '学历不限')
            job_data.append(educational)
            
            # 工作经验
            work_experience = sensors_data.get('jobYear', '经验不限')
            job_data.append(work_experience)
            
            # 工作标签
            work_tag_elements = job_element.select('div.tags div.tag')
            work_tag = json.dumps([tag.text.strip() for tag in work_tag_elements]) if work_tag_elements else "[]"
            job_data.append(work_tag)
            
            # 薪资
            salary_text = sensors_data.get('jobSalary', '面议')
            salary = [0, 0]  # 默认值
            salary_month = '12薪'  # 默认值
            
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
                        low, high = map(float, salary_range.split("-"))
                        salary = [int(low * 1000), int(high * 1000)]
                    else:
                        try:
                            salary_value = float(salary_range)
                            salary = [int(salary_value * 1000), int(salary_value * 1000)]
                        except:
                            salary = [0, 0]
                            
                # 处理纯"X万"或"X-X万"格式
                elif "万" in salary_text:
                    salary_range = salary_text.replace("万/年", "").replace("万/月", "").replace("万", "")
                    
                    if "-" in salary_range:
                        low, high = map(float, salary_range.split("-"))
                        salary = [int(low * 10000), int(high * 10000)]
                    else:
                        try:
                            salary_value = float(salary_range)
                            salary = [int(salary_value * 10000), int(salary_value * 10000)]
                        except:
                            salary = [0, 0]
                else:
                    # 其他情况(面议等)
                    salary = [0, 0]
                    salary_month = "0薪"
            except Exception as e:
                print(f"薪资解析出错({salary_text}): {str(e)}")
                salary = [0, 0]
                salary_month = "0薪"
            
            job_data.append(str(salary))
            job_data.append(salary_month)
            
            # 公司福利/待遇
            company_tags_elements = job_element.select('div.tags div.tag')
            if not company_tags_elements:
                company_tags_elements = job_element.select('div.e_text_abstract')
            company_tags = json.dumps([tag.text.strip() for tag in company_tags_elements]) if company_tags_elements else "[]"
            job_data.append(company_tags)
            
            # HR信息 - 前程无忧没有具体HR信息，设置默认值
            hr_work = "招聘专员"
            hr_name = "招聘专员"
            job_data.append(hr_work)
            job_data.append(hr_name)
            
            # 是否实习岗位(根据标题或薪资判断)
            is_practice = 1 if "实习" in title or "实习生" in title else 0
            job_data.append(is_practice)
            
            # 公司名称
            company_name = ""
            company_element = job_element.select_one('a.cname')
            if company_element:
                company_name = company_element.text.strip()
            elif 'jobComp' in sensors_data:
                company_name = sensors_data.get('jobComp', '')
            else:
                # 尝试其他可能的选择器
                company_element = job_element.select_one('div.bl a')
                company_name = company_element.text.strip() if company_element else "未知公司"
            job_data.append(company_name)
            
            # 公司头像
            logo_element = job_element.select_one('img.comlogo')
            logo_url = ""
            if logo_element and logo_element.has_attr('src'):
                logo_url = logo_element['src']
            job_data.append(logo_url)
            
            # 公司性质、融资、规模
            company_info_spans = job_element.select('span.dc')
            company_nature = ""
            company_status = "未融资"  # 默认值
            company_size = ""
            
            if company_info_spans:
                if len(company_info_spans) > 0:
                    company_nature = company_info_spans[0].text.strip()
                if len(company_info_spans) > 1:
                    company_status = company_info_spans[1].text.strip()
                if len(company_info_spans) > 2:
                    company_size = company_info_spans[2].text.strip()
            
            job_data.append(company_nature)
            job_data.append(company_status)
            
            # 公司规模处理
            company_people = [0, 100]  # 默认值
            if company_size:
                try:
                    if "-" in company_size:
                        size_range = company_size.replace("人", "")
                        min_size, max_size = map(int, size_range.split("-"))
                        company_people = [min_size, max_size]
                    elif "以上" in company_size:
                        min_size = int(company_size.replace("人以上", ""))
                        company_people = [min_size, 100000]
                    elif "以下" in company_size:
                        max_size = int(company_size.replace("人以下", ""))
                        company_people = [0, max_size]
                except:
                    company_people = [0, 100]  # 解析失败时的默认值
            
            job_data.append(str(company_people))
            
            # 详情URL
            job_id = sensors_data.get('jobId', '')
            detail_url = f"https://jobs.51job.com/all/co{job_id}.html" if job_id else ""
            
            if not detail_url:
                # 尝试从其他元素获取
                link_elements = job_element.select('a')
                for link in link_elements:
                    if link.has_attr('href') and ('job_detail' in link['href'] or 'jobs.51job.com' in link['href']):
                        detail_url = link['href']
                        if not detail_url.startswith('http'):
                            detail_url = f"https://we.51job.com{detail_url}"
                        break
            
            job_data.append(detail_url)
            
            # 公司URL
            company_id = sensors_data.get('companyId', '')
            company_url = f"https://jobs.51job.com/all/co{company_id}.html" if company_id else ""
            
            if not company_url and company_element and company_element.has_attr('href'):
                company_url = company_element['href']
                if not company_url.startswith('http'):
                    company_url = f"https://we.51job.com{company_url}"
            
            job_data.append(company_url)
            
            # 区域
            district = ""
            if "-" in address and len(address.split("-")) > 1:
                district = address.split("-")[1]
            job_data.append(district)
            
            return job_data
            
        except Exception as e:
            print(f"提取职位信息时出错: {str(e)}")
            import traceback
            traceback.print_exc()
            return None

    def clear_csv(self):
        """清理CSV文件，删除重复数据和空数据"""
        try:
            df = pd.read_csv('./temp.csv')
            
            # 重写表头
            with open('./temp.csv', 'w', newline='', encoding='utf8') as file:
                writer = csv.writer(file)
                writer.writerow([
                    "title", "address", "type", "educational", "workExperience", "workTag", 
                    "salary", "salaryMonth", "companyTags", "hrWork", "hrName", "pratice", 
                    "companyTitle", "companyAvatar", "companyNature", "companyStatus", 
                    "companyPeople", "detailUrl", "companyUrl", "dist"
                ])
            
            # 删除空行和重复数据
            df.dropna(inplace=True)
            df.drop_duplicates(inplace=True)
            
            # 处理薪资月份格式
            df['salaryMonth'] = df['salaryMonth'].map(lambda x: str(x).replace('薪', ''))
            
            print(f"清理后数据总数: {df.shape[0]}")
            return df.values
        except Exception as e:
            print(f"清理CSV文件出错: {str(e)}")
            return []

    def save_to_sql(self):
        """将CSV中的数据保存到数据库"""
        data = self.clear_csv()
        count = 0
        
        for job in data:
            try:
                # 使用 title、address 和 companyTitle 作为唯一标识
                job_obj, created = JobInfo.objects.get_or_create(
                    title=job[0],
                    address=job[1],
                    companyTitle=job[12],  # 以公司名称作为唯一约束
                    defaults={
                        "type": job[2],
                        "educational": job[3],
                        "workExperience": job[4],
                        "workTag": job[5],
                        "salary": job[6],
                        "salaryMonth": job[7],
                        "companyTags": job[8],
                        "hrWork": job[9],
                        "hrName": job[10],
                        "pratice": job[11],
                        "companyAvatar": job[13],
                        "companyNature": job[14],
                        "companyStatus": job[15],
                        "companyPeople": job[16],
                        "detailUrl": job[17],
                        "companyUrl": job[18],
                        "dist": job[19] if len(job) > 19 else ""
                    }
                )

                if created:
                    print(f"新增数据: {job[0]} - {job[1]} - {job[12]}")
                    count += 1
                else:
                    print(f"数据已存在，跳过: {job[0]} - {job[1]} - {job[12]}")
            except Exception as e:
                print(f"保存数据到数据库时出错: {str(e)}")
                continue
        
        print(f"成功保存 {count} 条数据到数据库")
        return count

    def save_to_csv(self, row_data):
        """将一行数据保存到CSV文件"""
        original_file = './temp.csv'
        backup_file = './backup_temp.csv'

        if not row_data:
            print("⚠️ 传入的数据为空，跳过写入！")
            return

        # 写入数据到主文件
        with open(original_file, 'a', newline='', encoding='utf8') as wf:
            writer = csv.writer(wf)
            writer.writerow(row_data)

        # 同时写入备份文件
        with open(backup_file, 'a', newline='', encoding='utf8') as wf:
            writer = csv.writer(wf)
            writer.writerow(row_data)

    def init(self):
        """初始化CSV文件"""
        if not os.path.exists('./temp.csv'):
            with open('./temp.csv', 'a', newline='', encoding='utf8') as wf:
                writer = csv.writer(wf)
                writer.writerow([
                    "title", "address", "type", "educational", "workExperience", "workTag", 
                    "salary", "salaryMonth", "companyTags", "hrWork", "hrName", "pratice", 
                    "companyTitle", "companyAvatar", "companyNature", "companyStatus", 
                    "companyPeople", "detailUrl", "companyUrl", "dist"
                ])

if __name__ == '__main__':
    # 创建爬虫实例，搜索Java职位，从第1页开始
    spider_obj = Job51Spider('Java', 1)
    # 初始化CSV文件
    spider_obj.init()
    # 开始爬取，爬到第5页
    spider_obj.main(5)
    # 保存到数据库
    spider_obj.save_to_sql()