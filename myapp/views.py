import hashlib
from django.shortcuts import render,redirect
from django.core.paginator import Paginator
from myapp.models import User, History
from .utils.error import *
from .utils import getHomeData, getCompanyStatusData
from .utils import getSelfInfo
from  .utils import getChangePasswordData
from .utils import getTableData
from .utils import getSalaryCharData
from .utils import testai
from  .utils import getHistoryData
from .utils import getcompanyCharData
from .utils import geteducationalData
from .utils import getSalaryPredictData
from flask import jsonify
import json
from django.http import JsonResponse
import pandas as pd
import numpy as np
from django.db import connection
from .utils import getJobTrendData
import requests
from django.views.decorators.csrf import csrf_exempt

# Create your views here.
def login(request):
    if request.method == 'GET':
        return render(request, 'login.html')
    else:
        uname = request.POST.get('username')
        pwd = request.POST.get('password')
        md5 = hashlib.md5()
        md5.update(pwd.encode())
        pwd = md5.hexdigest()
        try:
            user = User.objects.get(username=uname, password=pwd)
            request.session['username'] = user.username
            return redirect('/myapp/home')
        except :
            return errorResponse(request,'用户名或密码出错！')

def registry(request):
    if request.method == 'GET':
        return render(request,'registry.html')
    else:
        uname = request.POST.get('username')
        pwd = request.POST.get('password')
        checkpwd = request.POST.get('checkPassword')
        try:
            User.objects.get(username=uname)
        except :
            if not uname or not pwd or not checkpwd :return errorResponse(request,'不允许为空！')
            if pwd != checkpwd :return errorResponse(request,'两次密码不符合')
            md5 = hashlib.md5()
            md5.update(pwd.encode())
            pwd = md5.hexdigest()
            # print(pwd)
            User.objects.create(username=uname,password=pwd)
            return redirect('/myapp/login')
        return errorResponse(request,'该用户名已被注册')

def home(request):
    uname = request.session.get('username')
    userInfo = User.objects.get(username=uname)
    yea,month,day = getHomeData.getNowTime()
    userCreateData = getHomeData.getUserCreateTime()
    top6Users = getHomeData.getUserTop6()
    getHomeData.getAllTags()
    jobsLen,usersLen,educationsTop,salaryTop,addressTop,salaryMonthTop,praticeMax = getHomeData.getAllTags()
    jobsPBarDate = getHomeData.getAllJobPBar()
    TableData = getHomeData.getTableData()
    return render(request,'index.html',{
        'userInfo':userInfo
        ,'dateInfo':{'yea':yea,'month':month,'day':day},
        'userCreateData':userCreateData,
        'top6Users':top6Users,
        'tagDic':{
            'jobsLen':jobsLen,
            'usersLen':usersLen,
            'educationsTop':educationsTop,
            'salaryTop':salaryTop,'addressTop':addressTop,'salaryMonthTop':salaryMonthTop,
            'praticeMax':praticeMax
        },
        'jobsPBarDate':jobsPBarDate,
        'TableData':TableData
    })

def logOut(request):
    request.session.clear()
    return redirect('login')

def selfInfo(request):
    uname = request.session.get('username')
    userInfo = User.objects.get(username=uname)
    educational, workExperience, jobList = getSelfInfo.getPageData()
    if request.method == 'POST':
        getSelfInfo.changeSelfInfo(request.POST, request.FILES)
        userInfo = User.objects.get(username=uname)
    return render(request, 'selfInfo.html', {
        'userInfo': userInfo,
        'pageData': {
            'educational': educational,
            'workExperience': workExperience,
            'jobList': jobList
        }
    })

def changePassword(request):
    uname = request.session.get('username')
    userInfo = User.objects.get(username=uname)
    if request.method == 'POST':
        res = getChangePasswordData.changePassword(userInfo, request.POST)
        if res != None:
            return errorResponse(request, res)
        userInfo = User.objects.get(username=uname)
    return render(request, 'changePassword.html', {
        'userInfo': userInfo
    })

def tableData(request):
    uname = request.session.get('username')
    userInfo = User.objects.get(username=uname)
    
    # 获取搜索查询参数
    search_query = request.GET.get('search', '')
    
    # 获取数据，传递搜索参数
    tableData = getTableData.getTableData(search_query)
    
    paginator = Paginator(tableData, 5)
    cur_page = 1
    if request.GET.get('page'): cur_page = int(request.GET.get('page'))

    c_page = paginator.page(cur_page)

    page_range = []
    visibleNumber = 5
    min = int(cur_page - visibleNumber / 5)
    if min < 1:
        min = 1
    max = min + visibleNumber
    if max > paginator.page_range[-1]:
        max = paginator.page_range[-1]
    for i in range(min, max):
        page_range.append(i)

    return render(request, 'tableData.html', {
        'userInfo': userInfo,
        'c_page': c_page,
        'page_range': page_range,
        'paginator': paginator,
        'search_query': search_query  # 传递搜索关键词到模板
    })


def salaryChar(request):
    uname = request.session.get('username')
    userInfo = User.objects.get(username=uname)
    defaultEducation = '学历不限'
    defaultWorkExperience = '经验不限'
    if request.GET.get('educational'): defaultEducation = request.GET.get('educational')
    if request.GET.get('workExperience'): defaultWorkExperience = request.GET.get('workExperience')
    educations, workExperience1 = getSalaryCharData.getPageData()
    salaryList, barData, legends = getSalaryCharData.getBarData(defaultEducation, defaultWorkExperience)
    return render(request, 'salaryChar.html', {
        'userInfo': userInfo,
        'educations': educations,
        'workExperience1': workExperience1,
        'defaultEducation': defaultEducation,
        'defaultWorkExperience': defaultWorkExperience,
        'salaryList': salaryList,
        'barData': barData,
        'legends': legends,
    })

def save_chart(request):
    data = request.json  # 获取前端传来的 JSON 数据
    image_data = data.get("image")

    if not image_data:
        return  400

    analyzer = testai.AIImageAnalyzer()
    result = analyzer.analyze_image(image_data, prompt="请介绍这张图片的内容", stream=False)
    print("\nAI 分析结果：", result)

    return jsonify({"result": result})
def addHistory(request,jobId):
    uname = request.session.get('username')
    userInfo = User.objects.get(username=uname)
    getHistoryData.addHistory(userInfo, jobId)
    return redirect('historyTableData')
def historyTableData(request):
    uname = request.session.get('username')
    userInfo = User.objects.get(username=uname)
    historyData = getHistoryData.getHistoryData(userInfo)
    print(historyData)
    return render(request, 'historyTableData.html', {
        'userInfo': userInfo,
        'historyData': historyData,

    })
def removeHistory(request,hisId):
    getHistoryData.removeHistory(hisId)
    return redirect('historyTableData')

def company(request):
    uname = request.session.get('username')
    userInfo = User.objects.get(username=uname)
    typeList = getcompanyCharData.getPageData()
    type = 'all'
    if request.GET.get('type'):
        type = request.GET.get('type')
    rowBarData,columnBarData = getcompanyCharData.getCompanyBar(type)
    pieData = getcompanyCharData.getCompanyPie(type)
    pieData = sorted(pieData, key=lambda x: x['value'], reverse=True)[:25]
    return render(request, 'companyChar.html', {
        'userInfo': userInfo,
        'typeList': typeList,
        'type':type,
        'rowBarData': rowBarData,
        'columnBarData':columnBarData,
        'pieData': pieData,
    })

def educational(request):
    uname = request.session.get('username')
    userInfo = User.objects.get(username=uname)
    defaultEducation = '不限'
    if request.GET.get('educational'): defaultEducation = request.GET.get('educational')
    
    # 获取职位类型参数
    type = 'all'
    if request.GET.get('type'):
        type = request.GET.get('type')
        
    # 获取学历列表和职位类型列表
    educations = geteducationalData.getPageData()
    typeList = geteducationalData.getJobTypes()
    
    # 获取各经验层次的数据，传入职位类型参数
    workexperiences,chatDataClolumnOne,charDataColumnTwo,hasEmpty = geteducationalData.getExperienceData(defaultEducation, type)
    
    # 获取学历分布数据，传入职位类型参数
    barDataRow, barDataColumn = geteducationalData.getPeopleData(type)
    
    return render(request,'educationalChar.html',{
        'userInfo': userInfo,
        'educations': educations,
        'defaultEducation': defaultEducation,
        'typeList': typeList,
        'type': type,
        'workexperiences': json.dumps(workexperiences),
        'chatDataCloumnOne': json.dumps(chatDataClolumnOne),
        'charDataColumnTwo': json.dumps(charDataColumnTwo),
        'hasEmpty': hasEmpty,
        'barDataRow': barDataRow,
        'barDataColumn': barDataColumn
    })

def companyStatus(request):
    uname = request.session.get('username')
    userInfo = User.objects.get(username=uname)
    defaultType = '不限'
    if request.GET.get('type'): defaultType = request.GET.get('type')
    typeList = getCompanyStatusData.getPageData()
    technologyRow, technologyColumn = getCompanyStatusData.getTechnologyData(defaultType)
    companyStatusData = getCompanyStatusData.getCompanyStatusData()
    return render(request, 'companyStatus.html', {
        'userInfo': userInfo,
        'typeList': typeList,
        'defaultType': defaultType,
        'technologyRow': technologyRow,
        'technologyColumn': technologyColumn,
        'companyStatusData': companyStatusData,
    })

def salaryPredict(request):
    uname = request.session.get('username')
    userInfo = User.objects.get(username=uname)
    if request.method == 'GET':
        # 获取学历和工作经验选项
        typeList,educations,workExperience = getSalaryPredictData.getPageData()
        return render(request, 'salaryPredict.html', {
            'typeList':typeList,
            'educations': educations,
            'workExperience': workExperience,
            'userInfo': userInfo
        })
    elif request.method == 'POST':
        try:
            # 获取预测参数
            educational = request.POST.get('educational')
            workExperience = request.POST.get('workExperience')
            address = request.POST.get('address')
            type = request.POST.get('type')
            salary = getSalaryPredictData.predict(type,educational,workExperience,address)
            
            return JsonResponse({
                'salary': salary
            })
            
        except Exception as e:
            return JsonResponse({
                'error': str(e)
            }, status=500)

def jobTrendPredict(request):
    uname = request.session.get('username')
    userInfo = User.objects.get(username=uname)
    typeList = getJobTrendData.getPageData()
    
    # 固定预测天数为60天
    job_type = request.GET.get('type', 'all')
    days = 60
    print(job_type)
    predictor = getJobTrendData.JobTrendPredictor()
    trend_data = predictor.predict_future_trend(prediction_type='long_term', job_type=job_type)
    print(trend_data)
    # 计算统计信息
    if trend_data.get('historical'):
        historical_counts = [item['count'] for item in trend_data['historical']]
        avg_count = sum(historical_counts) / len(historical_counts) if historical_counts else 0
        max_count = max(historical_counts) if historical_counts else 0
        min_count = min(historical_counts) if historical_counts else 0
        
        stats = {
            'avg_count': round(avg_count, 2),
            'max_count': max_count,
            'min_count': min_count,
            'total_days': len(historical_counts)
        }
    else:
        stats = {}
    
    # 获取ARIMA参数
    arima_params = [1, 1, 1]  # 默认参数
    if trend_data.get('historical'):
        try:
            # 获取历史数据，并处理异常值
            df = predictor.get_historical_data(job_type)
            prepared_df = predictor.prepare_data(df)
            data_original = prepared_df['job_count']
            data_cleaned = predictor._handle_outliers(data_original)
            
            # 获取ARIMA最佳参数
            arima_params = predictor._determine_arima_params(data_cleaned)
        except Exception as e:
            print(f"获取ARIMA参数失败: {str(e)}")
    
    # 检查Prophet是否可用
    prophet_available = getattr(getJobTrendData, 'PROPHET_AVAILABLE', False)
    
    return render(request, 'jobTrendPredict.html', {
        'userInfo': userInfo,
        'trend_data': json.dumps(trend_data),
        'stats': stats,
        'typeList': typeList,
        'type': job_type,
        'arima_params': arima_params,
        'days': days,
        'prophet_available': prophet_available
    })


@csrf_exempt
def crawl(request):
    """处理网页爬取请求"""
    if request.method == 'POST':
        # 获取关键词和网站参数
        keyword = request.POST.get('keyword', '')
        website = request.POST.get('website', 'boss')  # 默认为Boss直聘
        
        # 移除了关键词检测逻辑，完全依赖前端验证
            
        try:
            # 使用爬虫模块爬取数据
            from .utils.crawler import crawl_website
            result = crawl_website(keyword, website)
            
            # 返回爬取结果，确保在此处不调用save_to_database，因为已经在爬虫模块中完成
            return JsonResponse(result)
            
        except Exception as e:
            # 记录详细错误信息以便调试
            import traceback
            error_msg = traceback.format_exc()
            print(f"爬取过程中出错: {error_msg}")
            
            return JsonResponse({
                'status': 'error',
                'message': f'爬取过程中出错: {str(e)}'
            })
    
    # 如果不是POST请求，返回错误
    return JsonResponse({
        'status': 'error',
        'message': '请使用POST方法发送请求'
    })

@csrf_exempt
def trained_model_predict(request):
    """
    使用已训练好的模型进行预测的API接口
    
    支持的POST参数:
        job_type: 工作类型，例如'C/C++'、'Python'等
        model_type: 模型类型，'arima'或'holtwinters'
    """
    if request.method != 'POST':
        return JsonResponse({
            'status': 'error',
            'message': '请使用POST方法'
        })
    
    # 获取请求参数
    job_type = request.POST.get('job_type', 'all')
    model_type = request.POST.get('model_type', 'arima').lower()
    
    # 验证参数
    if model_type not in ['arima', 'holtwinters']:
        return JsonResponse({
            'status': 'error',
            'message': '不支持的模型类型，请使用"arima"或"holtwinters"'
        })
    
    try:
        # 初始化预测器
        predictor = getJobTrendData.JobTrendPredictor()
        
        # 获取预测结果
        result = predictor.predict_with_trained_model(job_type=job_type, model_type=model_type)
        
        # 添加成功状态
        result['status'] = 'success'
        
        # 返回结果
        return JsonResponse(result)
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        })