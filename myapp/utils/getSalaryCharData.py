import json

from .getPublicData import *
from myapp.models import JobInfo


def getPageData():
    return list(educations.keys()), workExperience


def getBarData(defultEducation, defultWorkExperience):
    if defultEducation == '学历不限' and defultWorkExperience == '经验不限':
        jobs = JobInfo.objects.all()
    elif defultWorkExperience == '经验不限':
        jobs = JobInfo.objects.filter(educational=defultEducation)
    elif defultEducation == '学历不限':
        jobs = JobInfo.objects.filter(workExperience=defultWorkExperience)
    else:
        jobs = JobInfo.objects.filter(educational=defultEducation, workExperience=defultWorkExperience)
    jobsType = {}
    for j in jobs:
        if j.pratice == 0:
            if jobsType.get(j.type, -1) == -1:
                jobsType[j.type] = [json.loads(j.salary)[1]]
            else:
                jobsType[j.type].append(json.loads(j.salary)[1])

    barData = {}
    for k, v in jobsType.items():
        if not barData.get(k, 0):
            barData[k] = [0 for x in range(5)]
        for i in v:
            s = i / 1000
            if s < 10:
                barData[k][0] += 1
            elif s >= 10 and s < 20:
                barData[k][1] += 1
            elif s >= 20 and s < 30:
                barData[k][2] += 1
            elif s >= 30 and s < 40:
                barData[k][3] += 1
            else:
                barData[k][4] += 1

    legends = list(barData.keys())
    if len(legends) == 0: legends = None
    print(barData,legends)
    return salaryList, barData, legends


def averageFn(list):
    total = 0
    for i in list:
        total += i
    return round(total / len(list), 1)
















