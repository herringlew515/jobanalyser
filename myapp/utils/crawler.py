import requests
from bs4 import BeautifulSoup
import json
import re
import time
import random
import csv
import os
import pandas as pd
from django.utils import timezone
from django.db import connection
from myapp.models import JobInfo
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

class WebsiteCrawler:
    """
    基础网站爬虫类，用于爬取指定网站的数据
    """
    
    def __init__(self):
        # 设置请求头，模拟浏览器访问
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        # 初始化CSV文件
        self.init_csv()
        
    def init_csv(self):
        """初始化CSV文件，用于临时存储爬取的数据"""
        temp_csv = './temp.csv'
        if not os.path.exists(temp_csv):
            with open(temp_csv, 'w', newline='', encoding='utf8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    "title", "address", "type", "educational", "workExperience", 
                    "workTag", "salary", "salaryMonth", "companyTags", "hrWork", 
                    "hrName", "pratice", "companyTitle", "companyAvatar", "companyNature", 
                    "companyStatus", "companyPeople", "detailUrl", "companyUrl", "dist"
                ])
        
    def save_to_csv(self, row_data):
        """将数据保存到CSV文件"""
        if not row_data:
            print("传入的数据为空，跳过写入！")
            return
            
        # 写入数据
        with open('./temp.csv', 'a', newline='', encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow(row_data)
            
        # 同时创建备份
        with open('./backup_temp.csv', 'a', newline='', encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow(row_data)
        
    def fetch_page(self, url):
        """
        获取网页内容
        
        Args:
            url: 要爬取的URL
            
        Returns:
            BeautifulSoup对象
        """
        try:
            # 添加随机延迟，避免被目标网站封禁
            time.sleep(random.uniform(0.5, 2))
            
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()  # 如果请求不成功则抛出异常
            
            # 使用BeautifulSoup解析HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            return soup
        except Exception as e:
            print(f"爬取页面 {url} 时出错: {str(e)}")
            return None
            
    def save_to_database(self):
        """
        将CSV中的数据保存到数据库
        
        Returns:
            保存的记录数
        """
        try:
            # 显示当前工作目录
            print(f"当前工作目录: {os.getcwd()}")
            
            # 检查CSV文件是否存在
            csv_path = './temp.csv'
            if not os.path.exists(csv_path):
                print(f"错误: CSV文件不存在 - {os.path.abspath(csv_path)}")
                return 0
                
            print(f"CSV文件存在: {os.path.abspath(csv_path)}")
            
            # 检查CSV文件大小
            file_size = os.path.getsize(csv_path)
            print(f"CSV文件大小: {file_size} 字节")
            
            if file_size == 0:
                print("错误: CSV文件为空")
                return 0
                
            # 尝试读取CSV的前几行
            try:
                with open(csv_path, 'r', encoding='utf8') as f:
                    header = f.readline()
                    print(f"CSV文件头: {header}")
                    first_row = f.readline()
                    print(f"CSV第一行数据: {first_row}")
            except Exception as e:
                print(f"读取CSV文件前几行时出错: {str(e)}")
            
            # 清理数据
            try:
                df = pd.read_csv(csv_path)
                print(f"成功读取CSV文件，原始数据形状: {df.shape}")
                
                # 检查列名
                print(f"CSV文件列名: {list(df.columns)}")
                
                # 检查是否有空行或重复数据
                null_counts = df.isnull().sum()
                print(f"空值统计: {null_counts}")
                
                df.dropna(inplace=True)
                print(f"删除空值后的形状: {df.shape}")
                
                df.drop_duplicates(inplace=True)
                print(f"删除重复值后的形状: {df.shape}")
                
                # 处理薪资月份格式
                df['salaryMonth'] = df['salaryMonth'].map(lambda x: str(x).replace('薪', ''))
                
                # 检查是否有数据
                if df.empty:
                    print("错误: 处理后的DataFrame为空")
                    return 0
                
                # 获取数据条数
                count = 0
                total_rows = df.shape[0]
                print(f"总数据为：{total_rows}条")
                
                # 查看示例数据
                if total_rows > 0:
                    print("示例数据:")
                    print(df.iloc[0].to_dict())
                
                # 遍历数据并保存
                for i, job in enumerate(df.values):
                    try:
                        # 检查关键字段是否存在
                        if len(job) < 13:
                            print(f"错误: 第{i+1}行数据列数不足: {len(job)}")
                            continue
                            
                        print(f"处理第{i+1}行: {job[0]} - {job[1]} - {job[12]}")
                        
                        # 使用 title、address 和 companyTitle 作为唯一标识
                        job_obj, created = JobInfo.objects.get_or_create(
                            title=job[0],
                            address=job[1],
                            companyTitle=job[12],  # 以公司名称作为唯一约束
                            defaults={  # 只有当数据不存在时，才会使用 defaults 创建数据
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
                        print(f"保存第{i+1}行数据时出错: {str(e)}")
                        import traceback
                        traceback.print_exc()
                        continue
                        
                return count
                
            except Exception as e:
                print(f"处理CSV数据时出错: {str(e)}")
                import traceback
                traceback.print_exc()
                return 0
                
        except Exception as e:
            print(f"保存数据到数据库时出错: {str(e)}")
            import traceback
            traceback.print_exc()
            return 0

class BossZhipinCrawler(WebsiteCrawler):
    """
    Boss直聘网站专用爬虫，使用Selenium爬取
    """
    
    def __init__(self):
        super().__init__()
        
    def start_browser(self):
        """启动浏览器"""
        try:
            service = Service('./chromedriver.exe')
            options = webdriver.ChromeOptions()
            options.add_experimental_option('debuggerAddress', 'localhost:9222')
            browser = webdriver.Chrome(service=service, options=options)
            return browser
        except Exception as e:
            print(f"启动浏览器时出错: {str(e)}")
            # 备用方案：如果无法连接到已有的浏览器实例，则创建新的
            options = webdriver.ChromeOptions()
            options.add_argument(f"user-agent={self.headers['User-Agent']}")
            browser = webdriver.Chrome(options=options)
            return browser
    
    def crawl_jobs(self, url, page_count=1):
        """
        爬取Boss直聘职位信息，使用Selenium
        
        Args:
            url: 要爬取的URL
            page_count: 要爬取的页数
            
        Returns:
            爬取到的职位数据列表
        """
        all_jobs = []
        
        # 确保是搜索结果页
        if not url.startswith('https://www.zhipin.com'):
            url = 'https://www.zhipin.com/web/geek/job'
            
        # 获取浏览器实例
        browser = self.start_browser()
            
        for page in range(1, page_count + 1):
            try:
                # 构建带页码的URL
                page_url = f"{url}&page={page}" if '?' in url else f"{url}?page={page}"
                print(f"正在爬取页面: {page_url}")
                
                # 访问页面
                browser.get(page_url)
                time.sleep(5)  # 等待页面加载
                
                # 查找职位列表
                job_list = browser.find_elements(by=By.XPATH, value='//ul[@class="job-list-box"]/li')
                print(f"找到 {len(job_list)} 个职位项")
                
                for index, job in enumerate(job_list):
                    try:
                        print(f'正在爬取第 {index+1} 个数据')
                        
                        # 检查是否是猎头职位，如果是则跳过
                        try:
                            job.find_element(By.XPATH, ".//img[contains(@class,'job-tag-icon') and @alt='猎头']")
                            print("跳过猎头职位")
                            continue
                        except:
                            pass  # 不是猎头职位，继续处理
                        
                        # 提取职位信息
                        job_data = self._extract_job_info_selenium(job)
                        if job_data:
                            all_jobs.append(job_data)
                            # 保存到CSV
                            self.save_to_csv(job_data)
                    except Exception as e:
                        print(f"提取职位信息时出错: {str(e)}")
                        continue
                
            except Exception as e:
                print(f"爬取第 {page} 页时出错: {str(e)}")
                continue
                
        # 关闭浏览器
        try:
            browser.quit()
        except:
            pass
                
        return all_jobs
    
    def _extract_job_info_selenium(self, job_element):
        """从Selenium元素中提取职位信息"""
        try:
            job_data = []
            
            # 职位标题
            title = job_element.find_element(by=By.XPATH, value=".//a[@class='job-card-left']/div[@class='job-title clearfix']/span[@class='job-name']").text
            job_data.append(title)
            
            # 工作地点
            addresses = job_element.find_element(by=By.XPATH, value=".//a[@class='job-card-left']/div[@class='job-title clearfix']/span[@class='job-area-wrapper']/span").text.split('·')
            address = addresses[0]
            job_data.append(address)
            
            # 职位类型 (使用搜索关键词或默认分类)
            job_data.append("未分类")  # 将在保存时替换为实际搜索关键词
            
            # 学历要求和工作经验
            tag_list = job_element.find_elements(by=By.XPATH, value=".//a[@class='job-card-left']/div[contains(@class,'job-info')]/ul[@class='tag-list']/li")
            if len(tag_list) == 2:
                educational = tag_list[1].text
                workExperience = tag_list[0].text
            else:
                educational = tag_list[2].text if len(tag_list) > 2 else "学历不限"
                workExperience = tag_list[1].text if len(tag_list) > 1 else "经验不限"
                
            job_data.append(educational)
            job_data.append(workExperience)
            
            # 工作标签
            workTag = job_element.find_elements(by=By.XPATH, value='./div[contains(@class,"job-card-footer")]/ul[@class="tag-list"]/li')
            workTag = json.dumps(list(map(lambda x: x.text, workTag)))
            job_data.append(workTag)
            
            # 薪资
            salaries = job_element.find_element(by=By.XPATH, value=".//a[@class='job-card-left']/div[contains(@class,'job-info')]/span[@class='salary']").text
            if salaries.find("K") != -1:
                salaries = salaries.split('·')
                if len(salaries) == 1:
                    salary = list(map(lambda x: int(x) * 1000, salaries[0].replace('K','').split('-')))
                    salaryMonth = '0薪'
                else:
                    salary = list(map(lambda x: int(x) * 1000, salaries[0].replace('K','').split('-')))
                    salaryMonth = salaries[1]
                pratice = 0  # 正式岗位
            else:
                salary = list(map(lambda x: int(x), salaries.replace('元/天','').split('-')))
                salaryMonth = '0薪'
                pratice = 1  # 实习岗位
                
            job_data.append(str(salary))
            job_data.append(salaryMonth)
            
            # 公司福利标签
            companyTags = job_element.find_element(by=By.XPATH, value='./div[contains(@class,"job-card-footer")]/div[@class="info-desc"]').text
            if not companyTags:
                companyTags = '无'
            else:
                companyTags = json.dumps(companyTags.split('，'))
            job_data.append(companyTags)
            
            # HR信息
            hrName = job_element.find_element(by=By.XPATH, value=".//a[@class='job-card-left']/div[contains(@class,'job-info')]/div[@class='info-public']").text
            hrWork = job_element.find_element(by=By.XPATH, value=".//a[@class='job-card-left']/div[contains(@class,'job-info')]/div[@class='info-public']/em").text
            job_data.append(hrWork)
            job_data.append(hrName)
            
            # 是否为实习岗位
            job_data.append(pratice)
            
            # 公司信息
            companyTitle = job_element.find_element(by=By.XPATH, value=".//div[@class='job-card-right']/div[@class='company-info']/h3/a").text
            job_data.append(companyTitle)
            
            # 公司头像
            companyAvatar = job_element.find_element(by=By.XPATH, value=".//div[@class='job-card-right']/div[@class='company-logo']/a/img").get_attribute('src')
            job_data.append(companyAvatar)
            
            # 公司性质、融资、规模
            companyInfos = job_element.find_elements(by=By.XPATH, value=".//div[@class='job-card-right']/div[@class='company-info']/ul[@class='company-tag-list']/li")
            if len(companyInfos) == 3:
                companyNature = companyInfos[0].text
                companyStatus = companyInfos[1].text
                companyPeoples = companyInfos[2].text
            else:
                companyNature = companyInfos[0].text if len(companyInfos) > 0 else ""
                companyStatus = '未融资'
                companyPeoples = companyInfos[1].text if len(companyInfos) > 1 else ""
                
            job_data.append(companyNature)
            job_data.append(companyStatus)
            
            # 公司人数
            if companyPeoples != '10000人以上':
                try:
                    companyPeople = list(map(lambda x: int(x), companyPeoples.replace('人', '').split('-')))
                except:
                    companyPeople = [0, 100]
            else:
                companyPeople = [0, 10000]
            job_data.append(str(companyPeople))
            
            # 详情URL和公司URL
            detaiUrl = job_element.find_element(by=By.XPATH, value='.//a[@class="job-card-left"]').get_attribute('href')
            companyUrl = job_element.find_element(by=By.XPATH, value=".//div[@class='job-card-right']/div[@class='company-info']/h3/a").get_attribute('href')
            job_data.append(detaiUrl)
            job_data.append(companyUrl)
            
            # 区域
            if len(addresses) > 1:
                dist = addresses[1]
            else:
                dist = ''
            job_data.append(dist)
            
            return job_data
            
        except Exception as e:
            print(f"提取职位信息时出错: {str(e)}")
            return None

class Job51Crawler(WebsiteCrawler):
    """
    前程无忧专用爬虫
    """
    
    def __init__(self):
        super().__init__()
    
    def start_browser(self):
        """启动浏览器"""
        try:
            # 优先使用spider目录下的chromedriver
            chrome_driver_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'spider', 'chromedriver.exe')
            if not os.path.exists(chrome_driver_path):
                # 备用路径
                chrome_driver_path = './chromedriver.exe'
                if not os.path.exists(chrome_driver_path):
                    print("警告: 未找到chromedriver.exe，请确保它在spider目录或项目根目录下")
                    raise FileNotFoundError("ChromeDriver未找到")
            
            print(f"使用ChromeDriver: {chrome_driver_path}")
            service = Service(chrome_driver_path)
            
            # 尝试连接已有浏览器实例
            try:
                options = webdriver.ChromeOptions()
                options.add_experimental_option('debuggerAddress', 'localhost:9222')
                browser = webdriver.Chrome(service=service, options=options)
                return browser
            except Exception as e:
                print(f"连接已有浏览器实例失败: {str(e)}")
                # 创建新的浏览器实例
                options = webdriver.ChromeOptions()
                options.add_argument(f"user-agent={self.headers['User-Agent']}")
                browser = webdriver.Chrome(service=service, options=options)
                return browser
        except Exception as e:
            print(f"启动浏览器时出错: {str(e)}")
            raise
    
    def crawl_jobs(self, url, page_count=1):
        """
        爬取前程无忧职位信息，使用Selenium
        
        Args:
            url: 要爬取的URL
            page_count: 要爬取的页数
            
        Returns:
            爬取到的职位数据列表
        """
        all_jobs = []
        
        # 提取搜索关键词
        keyword = "未分类"
        if url and 'keyword=' in url:
            try:
                # 从URL中提取keyword参数
                import urllib.parse
                query_params = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
                keyword = query_params.get('keyword', '未分类')
            except:
                pass
                
        print(f"搜索关键词: {keyword}")
        
        # 确保是搜索结果页
        if not url.startswith('https://we.51job.com'):
            url = 'https://we.51job.com/pc/search?keyword=&searchType=2&keywordType='
        
        # 使用Selenium爬取
        print("使用Selenium爬取前程无忧...")
        browser = None
        try:
            browser = self.start_browser()
            
            # 先访问第一页
            print(f"正在使用Selenium爬取前程无忧页面: {url}")
            browser.get(url)
            time.sleep(5)  # 等待页面加载
            
            # 爬取第一页数据
            self._process_job_page(browser, keyword, all_jobs)
            
            # 爬取后续页面
            current_page = 1
            while current_page < page_count:
                try:
                    # 尝试查找并点击下一页按钮
                    next_button = None
                    
                    # 尝试多种可能的定位方式
                    try:
                        # 方法1：使用特定页码的li元素
                        next_page_num = current_page + 1
                        next_button = browser.find_element(By.XPATH, f"//li[@class='number'][text()='{next_page_num}']")
                    except:
                        pass
                    
                    if not next_button:
                        try:
                            # 方法2：使用下一页按钮
                            next_button = browser.find_element(By.XPATH, "//li[contains(@class, 'next-page')]")
                        except:
                            pass
                    
                    if not next_button:
                        try:
                            # 方法3：通过分页列表找到当前页的下一个元素
                            pagination = browser.find_elements(By.XPATH, "//ul[contains(@class, 'pagination')]/li")
                            for i, page_element in enumerate(pagination):
                                if 'active' in page_element.get_attribute('class'):
                                    if i + 1 < len(pagination):
                                        next_button = pagination[i + 1]
                                    break
                        except:
                            pass
                    
                    # 如果找到了下一页按钮，点击它
                    if next_button and next_button.is_displayed() and next_button.is_enabled():
                        print(f"点击第 {current_page + 1} 页")
                        next_button.click()
                        time.sleep(5)  # 等待页面加载
                        current_page += 1
                        
                        # 爬取当前页数据
                        self._process_job_page(browser, keyword, all_jobs)
                    else:
                        print("未找到下一页按钮或已到达最后一页")
                        break
                    
                except Exception as e:
                    print(f"切换到第 {current_page + 1} 页时出错: {str(e)}")
                    break
        
        except Exception as e:
            print(f"爬取过程中出错: {str(e)}")
            import traceback
            traceback.print_exc()
        
        finally:
            # 关闭浏览器
            if browser:
                try:
                    browser.quit()
                except:
                    pass
        
        return all_jobs
        
    def _process_job_page(self, browser, keyword, all_jobs):
        """处理一个职位页面，提取职位信息"""
        try:
            # 使用不同的选择器尝试定位职位列表
            job_elements = browser.find_elements(By.CSS_SELECTOR, 'div.joblist-item-job')
            if not job_elements:
                job_elements = browser.find_elements(By.CSS_SELECTOR, 'div.e-l-h')
            if not job_elements:
                job_elements = browser.find_elements(By.CSS_SELECTOR, 'div.e_list_item_main')
            
            print(f"找到 {len(job_elements)} 个职位项")
            
            for index, job_element in enumerate(job_elements):
                try:
                    print(f'正在爬取第 {index+1} 个数据')
                    
                    # 提取HTML并使用BeautifulSoup解析
                    job_html = job_element.get_attribute('outerHTML')
                    job_soup = BeautifulSoup(job_html, 'html.parser')
                    
                    # 提取职位信息
                    job_data = self._extract_job_info(job_soup, keyword)
                    if job_data:
                        all_jobs.append(job_data)
                        # 保存到CSV
                        self.save_to_csv(job_data)
                except Exception as e:
                    print(f"提取职位信息时出错: {str(e)}")
                    continue
        except Exception as e:
            print(f"处理页面数据时出错: {str(e)}")
            
        # 添加延迟，避免频繁请求
        time.sleep(random.uniform(2, 5))
    
    def _extract_job_info(self, job_element, job_type="未分类"):
        """从BeautifulSoup元素中提取前程无忧职位信息"""
        try:
            job_data = []
            
            # 基于提供的HTML样例更新选择器
            # 提取sensorsdata属性中的数据，这包含了职位的详细信息
            sensors_data = {}
            try:
                sensors_attr = job_element.get('sensorsdata')
                if sensors_attr:
                    sensors_data = json.loads(sensors_attr.replace('&quot;', '"'))
            except Exception as e:
                print(f"解析sensorsdata时出错: {str(e)}")
                
            # 职位标题
            if sensors_data and 'jobTitle' in sensors_data:
                title = sensors_data['jobTitle']
            else:
                title_element = job_element.select_one('span.jname')
                if not title_element:
                    title_element = job_element.select_one('a.e-job-title')
                if not title_element:
                    title_element = job_element.select_one('span.e_title')
                title = title_element.text.strip() if title_element else "未知职位"
            job_data.append(title)
            
            # 工作地点
            if sensors_data and 'jobArea' in sensors_data:
                address = sensors_data['jobArea']
            else:
                address_element = job_element.select_one('div.area')
                if not address_element:
                    address_element = job_element.select_one('span.e_area')
                if not address_element:
                    address_element = job_element.select_one('span.e-job-condition p[title^="工作地点"]')
                address = address_element.text.strip() if address_element else ""
            # 提取省份/城市
            province = address.split('·')[0] if '·' in address else address
            job_data.append(province)
            
            # 职位类型 (使用传入的关键词)
            job_data.append(job_type) 
            
            # 学历要求
            if sensors_data and 'jobDegree' in sensors_data:
                educational = sensors_data['jobDegree']
            else:
                education_element = job_element.select_one('span.e_edu')
                if not education_element:
                    education_element = job_element.select_one('span.e-job-condition p[title^="学历要求"]')
                educational = education_element.text.replace("学历要求：", "").strip() if education_element else "学历不限"
            job_data.append(educational)
            
            # 工作经验
            if sensors_data and 'jobYear' in sensors_data:
                workExperience = sensors_data['jobYear']
            else:
                exp_element = job_element.select_one('span.e_years')
                if not exp_element:
                    exp_element = job_element.select_one('span.e-job-condition p[title^="经验要求"]')
                workExperience = exp_element.text.replace("经验要求：", "").strip() if exp_element else "经验不限"
            job_data.append(workExperience)
            
            # 工作标签
            tag_elements = job_element.select('div.tags div.tag')
            if not tag_elements:
                tag_elements = job_element.select('div.e_lib a')
            # 限制只取前5个标签
            tag_elements = tag_elements[:5] if tag_elements and len(tag_elements) > 5 else tag_elements
            # 限制每个标签最多20个字符
            workTag = json.dumps(list(map(lambda x: x.text.strip()[:20], tag_elements))) if tag_elements else "[]"
            job_data.append(workTag)
            # 薪资
            if sensors_data and 'jobSalary' in sensors_data:
                salary_text = sensors_data['jobSalary']
            else:
                salary_element = job_element.select_one('span.sal')
                if not salary_element:
                    salary_element = job_element.select_one('p.e_salary')
                salary_text = salary_element.text.strip() if salary_element else "面议"
            
            # 处理薪资格式
            try:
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
                    try:
                        # 处理可能包含薪资月份的情况
                        salary_parts = salary_text.split('·')
                        salary_range = salary_parts[0]
                        
                        # 提取薪资月份
                        if len(salary_parts) > 1:
                            salary_month = salary_parts[1]
                        
                        # 处理包含千和万的混合单位
                        if "-" in salary_range:
                            range_parts = salary_range.split("-")
                            
                            # 处理左侧单位（千）
                            low_part = range_parts[0].strip()
                            if "千" in low_part:
                                low = float(low_part.replace("千", "")) * 1000
                            else:
                                low = float(low_part) * 1000  # 默认按千处理
                            
                            # 处理右侧单位（万）
                            high_part = range_parts[1].strip()
                            if "万" in high_part:
                                high = float(high_part.replace("万", "")) * 10000
                            else:
                                high = float(high_part) * 10000  # 默认按万处理
                            
                            salary = [int(low), int(high)]
                        else:
                            # 不包含范围的情况，取平均值
                            salary = [0, 0]
                    except Exception as e:
                        print(f"解析混合单位薪资格式出错: {salary_text}, {str(e)}")
                        salary = [0, 0]
                elif "千" in salary_text:
                    # 处理"X千"或"X-X千"格式
                    try:
                        # 处理可能包含薪资月份的情况
                        salary_parts = salary_text.split('·')
                        salary_range = salary_parts[0]
                        
                        # 提取薪资月份
                        if len(salary_parts) > 1:
                            salary_month = salary_parts[1]
                        
                        # 移除单位并处理范围
                        salary_range = salary_range.replace("千/月", "").replace("千", "").strip()
                        
                        if "-" in salary_range:
                            low, high = map(lambda x: float(x.strip()), salary_range.split("-"))
                            salary = [int(low * 1000), int(high * 1000)]
                        else:
                            try:
                                salary_value = float(salary_range)
                                salary = [int(salary_value * 1000), int(salary_value * 1000)]
                            except:
                                salary = [0, 0]
                    except Exception as e:
                        print(f"解析'千'单位薪资格式出错: {salary_text}, {str(e)}")
                        salary = [0, 0]
                elif "万" in salary_text:
                    # 年薪（万/年）或万/月
                    try:
                        # 处理可能包含薪资月份的情况
                        salary_parts = salary_text.split('·')
                        salary_range = salary_parts[0]
                        
                        # 提取薪资月份
                        if len(salary_parts) > 1:
                            salary_month = salary_parts[1]
                        
                        if "-" in salary_range:
                            range_parts = salary_range.split("-")
                            # 确保移除单位再转换
                            low = float(range_parts[0].replace("万/年", "").replace("万", "").strip()) * 10000
                            high = float(range_parts[1].replace("万/年", "").replace("万", "").strip()) * 10000
                            salary = [int(low), int(high)]
                        else:
                            # 单一数值
                            salary_value = float(salary_range.replace("万/年", "").replace("万", "").strip())
                            salary = [int(salary_value * 10000), int(salary_value * 10000)]
                    except Exception as e:
                        print(f"解析'万'单位薪资格式出错: {salary_text}, {str(e)}")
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
            
            # 公司福利标签
            welfare_elements = job_element.select('div.tags div.tag')
            if not welfare_elements:
                welfare_elements = job_element.select('div.e_text_abstract')
            companyTags = json.dumps(list(map(lambda x: x.text.strip(), welfare_elements))) if welfare_elements else "[]"
            job_data.append(companyTags)
            
            # HR信息 - 前程无忧可能没有具体的HR信息
            hrWork = "招聘专员"  # 默认值
            hrName = "招聘专员"   # 默认值
            job_data.append(hrWork)
            job_data.append(hrName)
            
            # 是否为实习岗位(根据标题判断)
            pratice = 1 if "实习" in title else 0
            job_data.append(pratice)
            
            # 公司信息
            company_id = ""
            if sensors_data and 'companyId' in sensors_data:
                company_id = sensors_data['companyId']
                
            company_element = job_element.select_one('a.cname')
            if not company_element:
                company_element = job_element.select_one('div.e_cname a')
            
            if not company_element and 'data-v-7ba6044f' in str(job_element):
                # 新版HTML结构
                company_element = job_element.select_one('div.bl a')
                
            companyTitle = company_element.text.strip() if company_element else "未知公司"
            job_data.append(companyTitle)
            
            # 公司头像
            logo_element = job_element.select_one('img.comlogo')
            if not logo_element:
                logo_element = job_element.select_one('div.e_icon img')
            
            # 安全地获取src属性
            companyAvatar = ""
            try:
                if logo_element and logo_element.has_attr('src'):
                    companyAvatar = logo_element['src']
            except:
                pass
            job_data.append(companyAvatar)
            
            # 公司性质、融资、规模
            # 从新版HTML结构中提取
            company_attrs = []
            company_nature_spans = job_element.select('span.dc')
            if company_nature_spans:
                for span in company_nature_spans:
                    company_attrs.append(span.text.strip())
            
            # 公司性质
            companyNature = company_attrs[0] if len(company_attrs) > 0 else ""
            job_data.append(companyNature)
            
            # 融资状态 - 前程无忧可能没有这个字段
            companyStatus = "未融资"  # 默认值
            job_data.append(companyStatus)
            
            # 公司人数
            company_size = company_attrs[2] if len(company_attrs) > 2 else ""
            
            # 处理公司人数格式
            if "人" in company_size:
                try:
                    if "-" in company_size:
                        size_range = company_size.replace("人", "")
                        companyPeople = list(map(lambda x: int(x), size_range.split("-")))
                    elif "以上" in company_size:
                        min_size = int(company_size.replace("人以上", ""))
                        companyPeople = [min_size, 100000]  # 上限设一个很大的值
                    elif "以下" in company_size:
                        max_size = int(company_size.replace("人以下", ""))
                        companyPeople = [0, max_size]
                    else:
                        companyPeople = [0, 100]  # 默认值
                except:
                    companyPeople = [0, 100]  # 解析失败时的默认值
            else:
                companyPeople = [0, 100]  # 无法识别的格式使用默认值
            
            job_data.append(str(companyPeople))
            
            # 详情URL
            job_id = ""
            if sensors_data and 'jobId' in sensors_data:
                job_id = sensors_data['jobId']
                detail_url = f"https://jobs.51job.com/all/co{job_id}.html"
            else:
                # 尝试从直接link获取
                detail_url = ""
                href_containers = job_element.select('a')
                for a in href_containers:
                    if a.has_attr('href') and (('job_detail' in a['href']) or ('jobs.51job.com' in a['href'])):
                        detail_url = a['href']
                        break
                
                # 如果没有找到详情URL，可能需要构建
                if not detail_url and job_id:
                    detail_url = f"https://jobs.51job.com/all/{job_id}.html"
                    
            if detail_url and not detail_url.startswith('http'):
                detail_url = f"https://we.51job.com{detail_url}"
                
            job_data.append(detail_url)
            
            # 公司URL
            company_url = ""
            if company_id:
                company_url = f"https://jobs.51job.com/all/co{company_id}.html"
            elif company_element and company_element.has_attr('href'):
                company_url = company_element['href']
                if company_url and not company_url.startswith('http'):
                    company_url = f"https://we.51job.com{company_url}"
            
            job_data.append(company_url)
            
            # 区域 (取地址的第二部分，如有)
            dist = address.split('·')[1] if '·' in address and len(address.split('·')) > 1 else ""
            job_data.append(dist)
            
            return job_data
            
        except Exception as e:
            print(f"提取职位信息时出错: {str(e)}")
            import traceback
            traceback.print_exc()
            return None

class Job58Crawler(WebsiteCrawler):
    """
    58同城专用爬虫
    """
    
    def crawl_jobs(self, url, page_count=1):
        """
        爬取58同城职位信息
        
        Args:
            url: 要爬取的URL
            page_count: 要爬取的页数
            
        Returns:
            爬取到的职位数据列表
        """
        # 简化实现，实际使用时需要根据网站HTML结构完善
        print("58同城爬虫功能尚未完全实现，将在未来版本添加")
        return []

def build_crawl_url(website, keyword):
    """
    根据网站和关键词构建爬取URL
    
    Args:
        website: 网站代码（boss/51job/58）
        keyword: 搜索关键词
        
    Returns:
        构建好的爬取URL
    """
    keyword = keyword.strip()
    if not keyword:
        return None
        
    if website == 'boss':
        # Boss直聘URL格式
        return f'https://www.zhipin.com/web/geek/job?query={keyword}'
    elif website == '51job':
        # 前程无忧URL格式
        return f'https://we.51job.com/pc/search?keyword={keyword}&searchType=2&keywordType='
    elif website == '58':
        # 58同城URL格式
        return f'https://bj.58.com/job/?key={keyword}'
    else:
        return None

def crawl_website(keyword, website):
    """
    根据关键词和网站类型爬取职位数据
    
    Args:
        keyword: 搜索关键词
        website: 网站类型(boss/51job/58)
    
    Returns:
        dict: 包含爬取结果的字典
    """
    # 清空临时CSV文件
    try:
        with open('./temp.csv', 'w', newline='', encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow([
                "title", "address", "type", "educational", "workExperience", 
                "workTag", "salary", "salaryMonth", "companyTags", "hrWork", 
                "hrName", "pratice", "companyTitle", "companyAvatar", "companyNature", 
                "companyStatus", "companyPeople", "detailUrl", "companyUrl", "dist"
            ])
    except Exception as e:
        print(f"清空临时文件时出错: {str(e)}")
    
    # 构建爬取URL
    url = build_crawl_url(website, keyword)
    if not url:
        return {
            'status': 'error',
            'message': '无效的网站类型或关键词'
        }
    
    # 根据网站类型选择对应的爬虫
    if website == 'boss':
        crawler = BossZhipinCrawler()
        # 爬取数据，将关键词传递给爬虫，在_extract_job_info方法中完善
        crawler.crawl_jobs(url, page_count=3)
        # 使用新方法保存到数据库
        count = crawler.save_to_database()
    elif website == '51job':
        crawler = Job51Crawler()
        crawler.crawl_jobs(url, page_count=3)
        count = crawler.save_to_database()
    elif website == '58':
        crawler = Job58Crawler()
        crawler.crawl_jobs(url, page_count=3)
        count = crawler.save_to_database()
    else:
        return {
            'status': 'error',
            'message': '暂不支持该网站的爬取'
        }
    
    # 返回结果
    if count > 0:
        return {
            'status': 'success',
            'count': count,
            'message': f'成功爬取并保存了 {count} 条职位数据',
            'website': website,
            'keyword': keyword
        }
    else:
        return {
            'status': 'error',
            'count': 0,
            'message': '未能爬取到有效数据',
            'website': website,
            'keyword': keyword
        } 

def import_csv_to_database(csv_path='backup_temp.csv'):
    """
    将指定CSV文件的数据导入到数据库
    
    Args:
        csv_path: CSV文件路径
        
    Returns:
        导入的记录数
    """
    try:
        # 检查CSV文件是否存在
        if not os.path.exists(csv_path):
            print(f"错误: CSV文件不存在 - {os.path.abspath(csv_path)}")
            return 0
            
        print(f"CSV文件存在: {os.path.abspath(csv_path)}")
        
        # 读取CSV数据
        df = pd.read_csv(csv_path)
        print(f"成功读取CSV文件，原始数据形状: {df.shape}")
        
        # 清理数据
        df.fillna({
                'dist': ''
            }, inplace=True)
        df.drop_duplicates(inplace=True)
        print(f"清理后数据形状: {df.shape}")
        
        # 导入数据
        count = 0
        for i, job in enumerate(df.values):
            try:
                job_obj, created = JobInfo.objects.get_or_create(
                    title=job[0],
                    address=job[1],
                    companyTitle=job[12],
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
                        "pratice": bool(int(job[11])),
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
                    print(f"导入数据: {job[0]} - {job[12]}")
                    count += 1
            except Exception as e:
                print(f"导入第{i+1}行数据时出错: {str(e)}")
                continue
                
        print(f"成功导入{count}条数据")
        return count
        
    except Exception as e:
        print(f"导入数据时出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return 0 