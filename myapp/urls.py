from django.urls import path,re_path
from myapp import views

urlpatterns = [
    path('login/',views.login,name='login'),
    path('registry/',views.registry,name='registry'),
    path('home/',views.home,name='home'),
    path('logOut/',views.logOut,name='logOut'),
    path('selfInfo/',views.selfInfo,name='selfInfo'),
    path('changePassword/',views.changePassword,name='changePassword'),
    path('tableData/',views.tableData,name = 'tableData'),
    path('salaryChar/',views.salaryChar,name = 'salaryChar'),
    path('save_chart/',views.save_chart,name = 'save_chart'),
    path('historyTableData/',views.historyTableData,name = 'historyTableData'),
    path('addHistory/<int:jobId>/',views.addHistory,name='historyTabelData'),
    path('removeHistory/<int:hisId>/',views.removeHistory,name='removeHistory'),
    path('company/',views.company,name='company'),
    path('educational/',views.educational,name = 'educational'),
    path('companyStatus/',views.companyStatus,name = 'companyStatus'),
    path('salaryPredict/', views.salaryPredict, name='salaryPredict'),
    path('jobTrendPredict/', views.jobTrendPredict, name='jobTrendPredict'),
    path('crawl/', views.crawl, name='crawl'),
    path('trained_model_predict/', views.trained_model_predict, name='trained_model_predict'),
]