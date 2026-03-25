import json

from .getPublicData import *
def getPageData():
    # 获取学历列表
    return list(educations.keys())

def getJobTypes():
    # 获取所有职位类型列表
    jobs = getAllJobs()
    typeData = []
    for i in jobs: typeData.append(i.type)
    return list(set(typeData)) # 将 typeData 转换为集合去重后再转换为列表返回

def getAverged(list):
    result = 0
    for i in list:
        result += i
    return round(result / len(list), 2)
def getExperienceData(educational, job_type='all'):
    hasEmpty = False
    
    # 构建基本查询条件
    if educational =='不限':
        jobs = JobInfo.objects.all()
    else:
        jobs = JobInfo.objects.filter(educational=educational)
    
    # 根据职位类型进一步筛选
    if job_type != 'all':
        jobs = jobs.filter(type=job_type)

    # 初始化工作经验字典和求职人数字典
    workExperiences = {exp: [] for exp in workExperience}  # 初始化工作经验字典
    workPeople = {exp: 0 for exp in workExperience}  # 初始化每个经验类别的求职人数
    for job in jobs:
        for k,v in workExperiences.items():
            if job.workExperience == k:
                if job.pratice ==0:
                    workExperiences[k].append(json.loads(job.salary)[1])
                    workPeople[k]+=1

    for k,v in workExperiences.items():
        try:
            workExperiences[k]= getAverged(v)
        except:
            workExperiences[k] = 0
    if len(jobs) ==0:
        hasEmpty = True
    return workExperience,list(workExperiences.values()),list(workPeople.values()),hasEmpty


def getPeopleData(job_type='all'):
    # 获取所有岗位数据
    if job_type == 'all':
        jobs = getAllJobs()
    else:
        jobs = JobInfo.objects.filter(type=job_type)
    
    educationData = {}
    for i in jobs:
        if educationData.get(i.educational,-1) == -1:
            educationData[i.educational] = 1
        else:
            educationData[i.educational] += 1
    return list(educationData.keys()), list(educationData.values())