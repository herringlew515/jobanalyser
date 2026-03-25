# run_django.py
import os
import sys
import webbrowser
from django.core.management import execute_from_command_line

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "boss.settings")  # 替换成你的项目名

webbrowser.open("http://127.0.0.1:8000")  # 自动打开浏览器
execute_from_command_line(["manage.py", "runserver", "127.0.0.1:8000"])
