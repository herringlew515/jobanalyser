import csv
import os
import shutil
import time
import django
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import json
from fake_useragent import UserAgent
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boss.settings')
django.setup()
from myapp.models import JobInfo

def clear_jobinfo_table():
    """清空 JobInfo 表数据"""
    from myapp.models import JobInfo
    JobInfo.objects.all().delete()
    print("JobInfo 表数据已清空！")

class spider(object):
    def __init__(self, type, page, cities):
        self.type = type  # 岗位关键字
        self.page = page  # 页码数
        self.cities = cities  # 城市列表
        self.spiderUrl = 'https://www.zhipin.com/web/geek/job?city=%s&position=100102&page=%s'
    # def __init__(self,type,page):
    #     self.type = type #岗位关键字
    #     self.page = page # 页码数
    #     # self.spiderUrl = 'https://www.zhipin.com/web/geek/job?query=%s&city=100010000&page=%s'
    #     self.spiderUrl = 'https://www.zhipin.com/web/geek/job?city=100010000&position=100101&page=%s'
    #     # city = 101010100,101020100,101280100,101280600,101210100,101030100,101110100,101190400,101200100,101230200,101250100,101270100,101180100,101040100



    def startBrowser(self):
        service = Service('./chromedriver.exe')
        options = webdriver.ChromeOptions()
        options.add_experimental_option('debuggerAddress', 'localhost:9222')
        ua = UserAgent()
        user_agent = ua.random
        options.add_argument(f"user-agent={user_agent}")
        # options.add_argument(
        #     'user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
        # options.add_experimental_option('excludeSwitches', ['enable-automation'])
        browser = webdriver.Chrome(service=service, options=options)
        return browser

   
    def main(self, page):
        for city in self.cities:
            # 这里用 for 循环遍历城市和页数
            for p in range(self.page, page + 1):  # 使用循环控制页面
                browser = self.startBrowser()
                print(f"正在爬取城市: {city}")
                print(f"正在爬取页面路径: {self.spiderUrl % (city, p)}")  # 使用城市信息动态构建 URL
                browser.get(self.spiderUrl % (city, p))  # 使用城市信息动态构建 URL
                time.sleep(10)

                job_list = browser.find_elements(by=By.XPATH, value='//ul[@class="job-list-box"]/li')  # 30个li
                for index, job in enumerate(job_list):
                    try:
                        jobData = []
                        print(f'正在爬取第 {index + 1} 个数据')
                        try:
                            job.find_element(By.XPATH, ".//img[contains(@class,'job-tag-icon') and @alt='猎头']")
                            is_headhunter = True  # 说明这个职位是猎头职位
                        except:
                            is_headhunter = False  # 没有找到猎头图标，说明不是猎头职位

                        if not is_headhunter:

                            # title
                            title = job.find_element(by=By.XPATH,
                                                     value=".//a[@class='job-card-left']/div[@class='job-title clearfix']/span[@class='job-name']").text
                            # address
                            addresses = job.find_element(by=By.XPATH,
                                                         value=".//a[@class='job-card-left']/div[@class='job-title clearfix']/span[@class='job-area-wrapper']/span").text.split(
                                '·')
                            address = addresses[0]
                            # dist
                            if len(addresses) != 1:
                                dist = addresses[1]
                            else:
                                dist = ''
                            # type
                            type = self.type

                            tag_list = job.find_elements(by=By.XPATH,
                                                         value=".//a[@class='job-card-left']/div[contains(@class,'job-info')]/ul[@class='tag-list']/li")
                            if len(tag_list) == 2:
                                # educational
                                educational = tag_list[1].text
                                # workExperience
                                workExperience = tag_list[0].text
                            else:
                                educational = tag_list[2].text
                                workExperience = tag_list[1].text

                            # print(educational, workExperience)

                            # hrname
                            hrName = job.find_element(by=By.XPATH,
                                                      value=".//a[@class='job-card-left']/div[contains(@class,'job-info')]/div[@class='info-public']").text

                            # hrwork
                            hrWork = job.find_element(by=By.XPATH,
                                                      value=".//a[@class='job-card-left']/div[contains(@class,'job-info')]/div[@class='info-public']/em").text

                            # print(educational, workExperience,hrname, hrwork)

                            workTag = job.find_elements(by=By.XPATH,
                                                        value='./div[contains(@class,"job-card-footer")]/ul[@class="tag-list"]/li')
                            workTag = json.dumps(list(map(lambda x: x.text, workTag)))

                            # pratice
                            pratice = 0

                            # salary
                            salaries = job.find_element(by=By.XPATH,
                                                        value=".//a[@class='job-card-left']/div[contains(@class,'job-info')]/span[@class='salary']").text
                            if salaries.find("K") != -1:
                                salaries = salaries.split('·')
                                if len(salaries) == 1:
                                    salary = list(map(lambda x: int(x) * 1000, salaries[0].replace('K', '').split('-')))
                                    # salaryMonth
                                    salaryMonth = '0薪'
                                else:
                                    # salary
                                    salary = list(map(lambda x: int(x) * 1000, salaries[0].replace('K', '').split('-')))
                                    salaryMonth = salaries[1]
                            else:
                                # salary
                                salary = list(map(lambda x: int(x), salaries.replace('元/天', '').split('-')))
                                # salarMonth
                                salaryMonth = '0薪'
                                pratice = 1
                            # print(workTag,salary,salaryMonth)

                            # companyTitle
                            companyTitle = job.find_element(by=By.XPATH,
                                                            value=".//div[@class='job-card-right']/div[@class='company-info']/h3/a").text

                            # print(companyTitle)

                            # companyAxatar
                            companyAvatar = job.find_element(by=By.XPATH,
                                                             value=".//div[@class='job-card-right']/div[@class='company-logo']/a/img").get_attribute(
                                'src')

                            companyInfos = job.find_elements(by=By.XPATH,
                                                             value=".//div[@class='job-card-right']/div[@class='company-info']/ul[@class='company-tag-list']/li")
                            if len(companyInfos) == 3:
                                # companyNature
                                companyNature = companyInfos[0].text
                                # companyStatus
                                companyStatus = companyInfos[1].text
                                # companyPeople
                                companyPeoples = companyInfos[2].text
                                if companyPeoples != '10000人以上':
                                    companyPeople = list(
                                        map(lambda x: int(x), companyInfos[2].text.replace('人', '').split('-')))
                                else:
                                    companyPeople = [0, 10000]
                            else:
                                # companyNature
                                companyNature = companyInfos[0].text
                                companyStatus = '未融资'
                                companyPeoples = companyInfos[1].text
                                if companyPeoples != '10000人以上':
                                    companyPeople = list(
                                        map(lambda x: int(x), companyInfos[1].text.replace('人', '').split('-')))
                                else:
                                    companyPeople = [0, 10000]
                            # companyTags
                            companyTags = job.find_element(by=By.XPATH,
                                                           value='./div[contains(@class,"job-card-footer")]/div[@class="info-desc"]').text
                            if not companyTags:
                                companyTags = '无'
                            else:
                                companyTags = json.dumps(companyTags.split('，'))
                            # detaiUrl
                            detaiUrl = job.find_element(by=By.XPATH,
                                                        value='.//a[@class="job-card-left"]').get_attribute('href')

                            # companyUrl
                            companyUrl = job.find_element(by=By.XPATH,
                                                          value=".//div[@class='job-card-right']/div[@class='company-info']/h3/a").get_attribute(
                                'href')

                            jobData.append(title)
                            jobData.append(address)
                            jobData.append(type)
                            jobData.append(educational)
                            jobData.append(workExperience)
                            jobData.append(workTag)
                            jobData.append(salary)
                            jobData.append(salaryMonth)
                            jobData.append(companyTags)
                            jobData.append(hrWork)
                            jobData.append(hrName)
                            jobData.append(pratice)
                            jobData.append(companyTitle)
                            jobData.append(companyAvatar)
                            jobData.append(companyNature)
                            jobData.append(companyStatus)
                            jobData.append(companyPeople)
                            jobData.append(detaiUrl)
                            jobData.append(companyUrl)
                            jobData.append(dist)

                            self.save_to_csv(jobData)

                    except Exception as e:
                        print(f"处理第 {index + 1} 条数据时出现错误: {e}")
                        pass

                browser.quit()  # 每个城市抓取完后退出浏览器

    def clear_csv(self):
        df = pd.read_csv('./temp.csv')
        with open('./temp.csv', 'w', newline='', encoding='utf8') as file:
            writer = csv.writer(file)
            writer.writerow(
                ["title", "address", "type", "educational", "workExperience", "workTag", "salary", "salaryMonth",
                 "companyTags",
                 "hrWork", "hrName", "pratice", "companyTitle", "companyAvatar", "companyNature", "companyStatus",
                 "companyPeople",
                 "detailUrl", "companyUrl", "dist"])

        df.dropna(inplace=True)
        df.drop_duplicates(inplace=True)
        df['salaryMonth'] = df['salaryMonth'].map(lambda x:x.replace('薪',''))
        print("总数据为%d" % df.shape[0])
        print(df.values)
        return df.values

    def save_to_sql(self):
        data = self.clear_csv()
        for job in data:
            # 使用 title、address 和 companyTitle 作为唯一标识，检查数据是否已存在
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
                    "dist": job[19]
                }
            )

            if created:
                print(f"新增数据: {job[0]} - {job[1]} - {job[12]}")
            else:
                print(f"数据已存在，跳过: {job[0]} - {job[1]} - {job[12]}")

    def save_to_csv(self, rowData):
        """爬取新数据前备份 temp.csv"""
        original_file = './temp.csv'
        backup_file = './backup_temp.csv'

        if not rowData:
            print("⚠️ 传入的数据为空，跳过写入！")
            return

        # 选择写入模式（清空 or 追加）
        with open(original_file, 'a', newline='', encoding='utf8') as wf:
            writer = csv.writer(wf)
            writer.writerow(rowData)

        with open(backup_file, 'a', newline='', encoding='utf8') as wf:
            writer = csv.writer(wf)
            writer.writerow(rowData)




    def init(self):
        if not os.path.exists('./temp.csv'):
            with open('./temp.csv', 'a', newline='', encoding='utf8')as wf:
                writer = csv.writer(wf)
                writer.writerow(
                ["title", "address", "type", "educational", "workExperience", "workTag", "salary", "salaryMonth","companyTags",
                 "hrWork", "hrName", "pratice", "companyTitle", "companyAvatar", "companyNature", "companyStatus", "companyPeople",
                 "detailUrl", "companyUrl", "dist"])

if __name__ == '__main__':
    # 城市列表，根据需要填入
    # city = 101010100,101020100,101280100,101280600,101210100,101030100,101110100,101190400,101200100,101230200,101250100,101270100,101180100,101040100

    cities = [
        "101010100",  # 北京
        "101020100",  # 上海
        "101280100",  # 深圳
        "101280600",  # 广州
        "101210100",  # 杭州
        "101030100",
        "101110100", "101190400","101200100","101230200","101250100","101270100","101180100","101040100"


    ]
    spiderObj = spider('C/C++', 1, cities)
    # spiderObj = spider('Java',1)
    spiderObj.init()
    spiderObj.main(10)
    spiderObj.save_to_sql()
