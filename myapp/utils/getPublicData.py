from myapp.models import *

monthList = ['January','February','March', 'April','May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
educations = {'博士':1,'硕士':2,'本科':3,'大专':4,'高中':5,'中专/中技':6,'初中及以下':7,'学历不限':8}
workExperience = ['经验不限','1-3年','3-5年','5-10年','10年以上']
salaryList = ['0-10K', '10-20K', '20-30K', '30-40K', '40以上']
def getAllUsers():
     return User.objects.all()

def getAllJobs():
    return JobInfo.objects.all()