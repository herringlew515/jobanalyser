from .getPublicData import *

def getPageData():
    jobs = getAllJobs()
    typeData = []
    for i in jobs: typeData.append(i.type)
    return list(set(typeData)) # 将 typeData 转换为集合去重后再转换为列表返回

def getCompanyBar(type):
    if type == 'all':
        jobs = JobInfo.objects.all()
    else:
        jobs = JobInfo.objects.filter(type=type)
    natureData = {}
    for i in jobs:
        if natureData.get(i.companyNature,-1)== -1:
            natureData[i.companyNature] = 1
        else:
                natureData[i.companyNature] += 1
    nutrueList = list(sorted(natureData.items(), key=lambda x: x[1], reverse=True))
    rowData =[]
    columnData = []
    for k,v in nutrueList:
        rowData.append(k)
        columnData.append(v)
    return rowData,columnData

def getCompanyPie(type):
    if type =='all':
        jobs = JobInfo.objects.all()
    else:
        jobs = JobInfo.objects.filter(type=type)
    addressData= {}
    for i in jobs:
        if addressData.get(i.address,-1) ==-1:
            addressData[i.address] = 1
        else:
            addressData[i.address] += 1
    result = []
    for k,v in addressData.items():
        result.append({
            'name':k,
            'value':v
        })
    return result

