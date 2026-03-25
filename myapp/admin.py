from django.contrib import admin
from myapp.models import JobInfo,User,History
# Register your models here.

class JobManager(admin.ModelAdmin):
    list_display = ["id","title", "address", "type", "educational", "workExperience", "workTag", "salary", "salaryMonth","companyTags",
                 "hrWork", "hrName", "pratice", "companyTitle", "companyAvatar", "companyNature", "companyStatus", "companyPeople",
                 "detailUrl", "companyUrl", "dist"]
    list_editable = ["address","type", "educational", "workExperience", "workTag", "salary", "salaryMonth","companyTags",
                 "hrWork", "hrName", "pratice", "companyTitle", "companyAvatar", "companyNature", "companyStatus", "companyPeople",
                 "detailUrl", "companyUrl", "dist"]
    list_display_links = ["title"]
    list_filter = ["type"]
    search_fields = ["title", "address"]
    readonly_fields = ["id"]
    list_per_page = 20
    date_hierarchy = "createTime"

class UserManager(admin.ModelAdmin):
    list_display = ["id", "username", "password", "educational", "workExperience", "address", "work","avatar","createTime"]
    list_display_links = ["username"]
    list_editable = ["password", "educational", "workExperience", "address", "work","avatar"]
    search_fields = ["username"]
    readonly_fields = ["id"]
    list_per_page = 20
    date_hierarchy = "createTime"

class HistoryManager(admin.ModelAdmin):
    list_display = ["id","job","user","count"]
admin.site.register(JobInfo,JobManager)
admin.site.register(User,UserManager)
admin.site.register(History,HistoryManager)