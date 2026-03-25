import os
import django
import sys
import random
from datetime import datetime, timedelta
from collections import defaultdict
import math

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boss.settings')
django.setup()

# 导入模型
from myapp.models import JobInfo
from django.db.models import Count
from django.db import transaction

def update_job_dates():
    # 获取当前数据的日期分布
    print("读取当前数据...")
    total = JobInfo.objects.count()
    if total == 0:
        print("没有找到任何记录")
        return
    
    # 设置新的日期范围
    # 从2024年1月1日开始，分布到2024年4月20日
    start_date = datetime(2025, 1, 1).date()
    end_date = datetime(2025, 4, 30).date()
    days_range = (end_date - start_date).days + 1
    
    print(f"将更新日期范围从 {start_date} 到 {end_date}，共 {days_range} 天")
    print(f"总共有 {total} 条记录")
    
    # 获取不同工作类型的统计
    type_counts = list(JobInfo.objects.values('type').annotate(count=Count('id')).order_by('-count'))
    print("\n当前工作类型分布:")
    type_distribution = {}
    all_job_types = []
    for i, t in enumerate(type_counts):
        job_type = t['type']
        all_job_types.append(job_type)
        type_distribution[job_type] = t['count']
        print(f"{i+1}. {job_type}: {t['count']} 条记录")
    
    # 让用户选择要更新的工作类型
    print("\n请选择要更新的工作类型(输入类型名称或序号，多个用逗号分隔，输入'all'更新所有类型):")
    type_choice = input("你的选择: ").strip()
    
    selected_types = []
    
    if type_choice.lower() == 'all':
        selected_types = all_job_types
        print("将更新所有工作类型")
    else:
        # 分割输入的选项
        choices = [choice.strip() for choice in type_choice.split(',') if choice.strip()]
        
        for choice in choices:
            # 尝试将选择解析为数字索引
            try:
                idx = int(choice)
                if 1 <= idx <= len(type_counts):
                    job_type = type_counts[idx-1]['type']
                    if job_type not in selected_types:
                        selected_types.append(job_type)
                else:
                    print(f"警告: 序号 {idx} 超出范围，已忽略")
            except ValueError:
                # 不是数字，检查是否是工作类型名称
                if choice in all_job_types:
                    if choice not in selected_types:
                        selected_types.append(choice)
                else:
                    print(f"警告: 未找到工作类型 '{choice}'，已忽略")
    
    if not selected_types:
        print("未选择任何工作类型，操作已取消")
        return
    
    print(f"\n已选择以下工作类型进行更新:")
    total_selected = 0
    for t in selected_types:
        count = type_distribution.get(t, 0)
        total_selected += count
        print(f"{t}: {count} 条记录")
    print(f"总计: {total_selected} 条记录将被更新")
    
    # 确认是否继续
    confirm = input("\n确定要更新选定的记录吗? (y/n): ")
    if confirm.lower() != 'y':
        print("操作已取消")
        return
    
    print("\n请选择数据分布趋势:")
    print("1. 下降趋势")
    print("2. 上升趋势")
    print("3. 上下浮动")
    print("4. 平滑递增")
    print("5. 岗位数量递增")
    print("6. 岗位数量随时间平滑上升")
    print("7. 岗位数量随时间平滑浮动")
    print("8. 岗位数量随时间不稳定的上升")
    print("输入序号或关键词，回车默认'上下浮动'")
    trend_choice = input("你的选择: ").strip()
    
    if trend_choice in ['1', '下降趋势']:
        trend_type = 'down'
    elif trend_choice in ['2', '上升趋势']:
        trend_type = 'up'
    elif trend_choice in ['4', '平滑递增']:
        trend_type = 'smooth_up'
    elif trend_choice in ['5', '岗位数量递增']:
        trend_type = 'count_increase'
    elif trend_choice in ['6', '岗位数量随时间平滑上升']:
        trend_type = 'smooth_count_increase'
    elif trend_choice in ['7', '岗位数量随时间平滑浮动']:
        trend_type = 'smooth_count_float'
    elif trend_choice in ['8', '岗位数量随时间不稳定的上升']:
        trend_type = 'unstable_count_increase'
    else:
        trend_type = 'float'
    print(f"已选择趋势类型: {trend_type}")
    
    if trend_type in ['count_increase', 'smooth_count_increase', 'smooth_count_float', 'unstable_count_increase']:
        # 询问岗位数量趋势的具体参数
        print("\n配置岗位数量趋势参数:")
        try:
            start_count = int(input("起始日平均岗位数 (默认: 5): ") or "5")
            end_count = int(input("结束日平均岗位数 (默认: 30): ") or "30")
            
            if trend_type == 'smooth_count_float':
                # 平滑浮动参数
                variance = float(input("日波动幅度 (0-1之间，默认: 0.2): ") or "0.2")
                cycle_days = int(input("波动周期天数 (默认: 14): ") or "14")
                print(f"岗位数量将在平均值附近平滑浮动，周期为{cycle_days}天，日波动幅度为{variance*100}%")
            elif trend_type == 'unstable_count_increase':
                # 不稳定上升参数
                variance = float(input("不稳定程度 (0-1之间，默认: 0.4): ") or "0.4")
                shock_prob = float(input("剧烈波动概率 (0-1之间，默认: 0.15): ") or "0.15")
                print(f"岗位数量将从平均每日{start_count}个不稳定增长到{end_count}个，波动程度为{variance*100}%，有{shock_prob*100}%概率出现剧烈波动")
            else:
                # 常规参数
                variance = float(input("日波动幅度 (0-1之间，默认: 0.2): ") or "0.2")
                print(f"岗位数量将从平均每日{start_count}个增长到{end_count}个，日波动幅度为{variance*100}%")
        except ValueError:
            print("输入无效，使用默认值")
            start_count = 5
            end_count = 30
            variance = 0.2
            cycle_days = 14
            shock_prob = 0.15
    
    try:
        # 使用事务来确保数据一致性
        with transaction.atomic():
            # 为每种工作类型配置多个高峰期
            type_peak_periods = {}
            num_peaks = 3  # 每种类型设置3个高峰期
            period_length = days_range / (len(selected_types) * num_peaks) if selected_types else days_range
            for i, job_type in enumerate(selected_types):
                # 计算该类型的多个高峰期中点
                peaks = []
                for j in range(num_peaks):
                    peak_center = start_date + timedelta(days=int((i * num_peaks + j + 0.5) * period_length))
                    peaks.append(peak_center)
                type_peak_periods[job_type] = peaks
                print(f"工作类型 {job_type} 的高峰期设置在 {[str(p) for p in peaks]}")
            
            # 计算每天的基础岗位数量
            if trend_type in ['count_increase', 'smooth_count_increase', 'smooth_count_float', 'unstable_count_increase']:
                daily_job_counts = {}
                
                # 生成周期性波动的基准值
                base_values = []
                for day in range(days_range):
                    # 线性插值计算基础趋势
                    progress = day / (days_range - 1) if days_range > 1 else 0.5
                    
                    if trend_type == 'smooth_count_float':
                        # 平滑浮动模式：围绕均值的正弦波浮动
                        avg_count = (start_count + end_count) / 2
                        amplitude = (end_count - start_count) / 4  # 振幅为差值的1/4
                        # 添加正弦波动
                        sine_value = math.sin(2 * math.pi * day / cycle_days)
                        base_count = avg_count + amplitude * sine_value
                    elif trend_type == 'unstable_count_increase':
                        # 不稳定上升：使用非线性函数+随机冲击
                        # 使用幂函数使增长不规则
                        power = random.uniform(0.8, 1.5)
                        smooth_progress = progress ** power
                        base_count = start_count + smooth_progress * (end_count - start_count)
                        
                        # 随机添加剧烈波动
                        if random.random() < shock_prob:
                            shock_factor = random.choice([0.7, 1.3])  # 30%的上下波动
                            base_count *= shock_factor
                    elif trend_type == 'smooth_count_increase':
                        # 平滑上升：使用平方函数使增长更平滑
                        smooth_progress = progress ** 1.2
                        base_count = start_count + smooth_progress * (end_count - start_count)
                    else:
                        # 常规递增
                        base_count = start_count + progress * (end_count - start_count)
                    
                    # 添加随机波动
                    current_date = start_date + timedelta(days=day)
                    daily_variance = base_count * variance
                    count = max(1, int(random.normalvariate(base_count, daily_variance)))
                    daily_job_counts[current_date] = count
                    
                print("已生成每日岗位数量分布表")
                
                # 为各工作类型分配不同比例
                type_ratios = {}
                remaining_ratio = 1.0
                
                # 按记录数比例分配，小类型至少保证有10%的份额
                for job_type in selected_types[:-1]:  # 除了最后一种类型
                    ratio = max(0.1, type_distribution.get(job_type, 0) / total_selected)
                    if remaining_ratio - ratio < 0.1:  # 确保剩余比例不小于10%
                        ratio = remaining_ratio - 0.1
                    type_ratios[job_type] = ratio
                    remaining_ratio -= ratio
                
                # 最后一种类型分配剩余比例
                type_ratios[selected_types[-1]] = remaining_ratio
                
                print("工作类型岗位数量分配比例:")
                for job_type, ratio in type_ratios.items():
                    print(f"  {job_type}: {ratio*100:.1f}%")
            
            # 更新记录
            updated = 0
            for job_type in selected_types:
                jobs = JobInfo.objects.filter(type=job_type)
                peaks = type_peak_periods.get(job_type, [start_date + timedelta(days=days_range//2)])
                print(f"正在更新 {job_type} 的记录...")
                n = jobs.count()
                
                # 对记录排序，确保顺序一致性
                if trend_type in ['smooth_up', 'count_increase', 'smooth_count_increase', 'smooth_count_float', 'unstable_count_increase']:
                    # 为了平滑递增，需要对记录进行均匀处理
                    jobs = jobs.order_by('id')
                
                if trend_type in ['count_increase', 'smooth_count_increase', 'smooth_count_float', 'unstable_count_increase']:
                    # 计算此类型总共应分配的记录数
                    ratio = type_ratios.get(job_type, 1.0 / len(selected_types))
                    
                    # 按日期分配记录
                    job_dates = []
                    for date, count in daily_job_counts.items():
                        # 根据比例计算这个类型这一天应有的记录数
                        type_count = max(1, int(round(count * ratio)))
                        job_dates.extend([date] * type_count)
                    
                    # 如果生成的日期数与实际记录数不同，需要调整
                    if len(job_dates) < n:
                        # 日期不够，随机重复一些日期
                        additional_dates = random.choices(job_dates, k=n-len(job_dates))
                        job_dates.extend(additional_dates)
                    elif len(job_dates) > n:
                        # 日期太多，随机选择n个
                        job_dates = random.sample(job_dates, n)
                    
                    # 随机打乱日期顺序，使分配更自然
                    random.shuffle(job_dates)
                    
                    # 分配日期给记录
                    for idx, job in enumerate(jobs):
                        job.createTime = job_dates[idx]
                        job.save()
                        updated += 1
                        if updated % 500 == 0:
                            print(f"已更新 {updated} 条记录...")
                else:
                    for idx, job in enumerate(jobs):
                        # 随机选择一个高峰期
                        peak_center = random.choice(peaks)
                        sigma = days_range / (6 * num_peaks)
                        
                        # 根据趋势调整日期
                        if trend_type == 'down':
                            # 下降趋势：越靠前的记录日期越新
                            base = end_date - timedelta(days=int(idx * days_range / n))
                            new_date = base + timedelta(days=int(random.gauss(0, sigma)))
                        elif trend_type == 'up':
                            # 上升趋势：越靠后的记录日期越新
                            base = start_date + timedelta(days=int(idx * days_range / n))
                            new_date = base + timedelta(days=int(random.gauss(0, sigma)))
                        elif trend_type == 'smooth_up':
                            # 平滑递增：使用非线性函数使数据分布更加平滑
                            if n <= 1:
                                # 如果只有一条记录，放在时间范围中间
                                progress = 0.5
                            else:
                                # 计算进度百分比，从0到1
                                progress = idx / (n - 1)
                            
                            # 应用平方函数使增长更加平滑（开始慢，后面快）
                            smooth_progress = progress ** 1.5  # 可以调整指数控制平滑度
                            
                            # 计算基于平滑函数的日期
                            days_from_start = int(smooth_progress * days_range)
                            
                            # 添加少量随机波动，使数据更自然（约±3天的波动）
                            random_days = int(random.gauss(0, min(3, days_range * 0.02)))
                            
                            # 设置新日期
                            new_date = start_date + timedelta(days=days_from_start + random_days)
                        else:
                            # 上下浮动：多高峰期分布
                            days_from_peak = int(random.gauss(0, sigma))
                            new_date = peak_center + timedelta(days=days_from_peak)
                        
                        # 确保日期在有效范围内
                        if new_date < start_date:
                            new_date = start_date
                        elif new_date > end_date:
                            new_date = end_date
                        
                        job.createTime = new_date
                        job.save()
                        updated += 1
                        if updated % 500 == 0:
                            print(f"已更新 {updated} 条记录...")
            print(f"成功更新了 {updated} 条记录")
    
    except Exception as e:
        print(f"更新过程中发生错误: {str(e)}")
        return

    # 验证更新结果
    print("\n===== 更新后的按月份分布 =====")
    
    # 按工作类型显示日期分布
    print("\n===== 按工作类型的日期分布 =====")
    
    for job_type in selected_types:
        print(f"\n{job_type} 的日期分布:")
        type_date_counts = defaultdict(int)
        jobs_of_type = JobInfo.objects.filter(type=job_type)
        
        # 按月份统计
        for job in jobs_of_type:
            month = job.createTime.strftime('%Y-%m')
            type_date_counts[month] += 1
        
        # 显示月份分布
        for month, count in sorted(type_date_counts.items()):
            print(f"{month}: {count} 条记录")

if __name__ == "__main__":
    update_job_dates() 