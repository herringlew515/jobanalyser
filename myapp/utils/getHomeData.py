import json

from .getPublicData import *
import time



def getNowTime():
    timeFormat = time.localtime()
    yer = timeFormat.tm_year
    mon = timeFormat.tm_mon
    day = timeFormat.tm_mday
    return yer, monthList[mon-1], day

def getUserCreateTime():
    users = getAllUsers()
    data = {}
    for u in users:
        if data.get(str(u.createTime)) == None:
            data[str(u.createTime)] = 1
        else:
            data[str(u.createTime)] += 1
    result = []
    for k,v in data.items():
        result.append({
            'name':k,
            'value':v
        })
    return result

def getUserTop6():
    users = getAllUsers()
    def sort_fn(item):
        return time.mktime(time.strptime(str(item.createTime),'%Y-%m-%d'))
    users = list(sorted(users , key=sort_fn, reverse=True))[:6]
    return users


def getAllTags():
    jobs = JobInfo.objects.all()
    users = User.objects.all()
    educationsTop = '学历不限'
    salaryTop = 0
    salaryMonthTop = 0
    practice = {}
    address = {}

    for job in jobs:
        if educations[job.educational] < educations[educationsTop]:
            educationsTop = job.educational
        if not job.pratice == 1:
            salary = json.loads(job.salary)[1]
            if salaryTop < salary:
                salaryTop = salary
        if int(job.salaryMonth) > salaryMonthTop:
            salaryMonthTop = int(job.salaryMonth)
        if address.get(job.address,-1) == -1:
            address[job.address] = 1
        else:
            address[job.address] += 1
        if practice.get(job.pratice, -1) == -1:
            practice[job.pratice] = 1
        else:
            practice[job.pratice] += 1
    addressStr = sorted(address.items(),key=lambda x: x[1], reverse=True)[:3]
    addressTop = ''
    practiceMax = sorted(practice.items(), key=lambda x: x[1], reverse=True)
    for index,item in enumerate(addressStr):
        if index == len(addressStr) - 1:
            addressTop += item[0]
        else:
            addressTop += item[0] +','
    return len(jobs), len(users), educationsTop, salaryTop, addressTop,salaryMonthTop, practiceMax[0][0]

def getAllJobPBar():
    jobs = getAllJobs()
    tempData = {}
    for job in jobs:
        if tempData.get(str(job.createTime), -1) == -1:
            tempData[str(job.createTime)] = 1
        else:
            tempData[str(job.createTime)] += 1

    def sort_fn(item):

        item = list(item)
        return time.mktime(time.strptime(str(item[0]),'%Y-%m-%d'))


    result = list(sorted(tempData.items(), key=sort_fn, reverse=False))

    print(result)
    def map_fn(item):
        item = list(item)
        item.append(round(item[1] / len(jobs), 3))
        return item

    result = list(map(map_fn, result))
    print(result)
    return result

def getTableData():
    jobs = getAllJobs()
    for i in jobs:
        i.workTag = '/'.join(json.loads(i.workTag))
        if i.companyTags != "无":
            tags = json.loads(i.companyTags)
            if tags and isinstance(tags, list):
                # 如果是二维列表，取第一个元素，否则直接拼接
                if isinstance(tags[0], list):
                    tag_list = tags[0]
                else:
                    tag_list = tags
                i.companyTags = '/'.join(tag_list).split('，')
            else:
                i.companyTags = []
        if i.companyPeople == "[0,10000]":
            i.companyPeople = "10000人以上"
        else:
            i.companyPeople = json.loads(i.companyPeople)
            i.companyPeople = list(map(lambda x: str(x) + '人', i.companyPeople))
            i.companyPeople = '-'.join(i.companyPeople)
        i.salary = json.loads(i.salary)[1]
    return jobs
