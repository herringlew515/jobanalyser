import json
from .getPublicData import *


def getTableData(search_query=None):
    jobs = getAllJobs()
    
    # 如果有搜索查询，按岗位名称筛选
    if search_query:
        jobs = [job for job in jobs if search_query.lower() in job.title.lower()]

    def map_fn(item):
        item.salary = json.loads(item.salary)
        item.companyPeople = json.loads(item.companyPeople)
        item.workTag = json.loads(item.workTag)
        if item.companyTags != '无':
            tags = json.loads(item.companyTags)
            if tags and isinstance(tags, list):
                # 如果是二维列表，取第一个元素，否则直接拼接
                if isinstance(tags[0], list):
                    tag_list = tags[0]
                else:
                    tag_list = tags
                item.companyTags = '/'.join(tag_list).split('，')
            else:
                item.companyTags = []
        if not item.pratice:
            item.salary = list(map(lambda x: str(int(x / 1000)), item.salary))
        else:
            item.salary = list(map(lambda x: str(x), item.salary))
        item.salary = '-'.join(item.salary)
        item.companyPeople = list(map(lambda x: str(x), item.companyPeople))
        item.companyPeople = '-'.join(item.companyPeople)
        return item

    jobs = list(map(map_fn, jobs))
    return jobs
