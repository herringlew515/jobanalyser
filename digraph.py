from graphviz import Digraph

# 创建一个系统实现的整体流程图
dot = Digraph(format='png')
dot.attr(rankdir='LR', size='8,5')

# 系统模块
dot.node('A', '用户登录/注册')
dot.node('B', '进入首页')
dot.node('C', '个人中心（信息修改/密码修改）')
dot.node('D', '数据统计（总览/历史记录）')
dot.node('E', '一键爬虫数据')
dot.node('F', '可视化图表（薪资/企业/学历/融资）')
dot.node('G', '预测分析（薪资/岗位趋势）')
dot.node('H', '后台管理模块')

# 添加流程线
dot.edge('A', 'B', label='登录成功')
dot.edge('B', 'C', label='点击个人中心')
dot.edge('B', 'D', label='点击数据统计')
dot.edge('B', 'E', label='点击开始爬取')
dot.edge('B', 'F', label='查看图表分析')
dot.edge('B', 'G', label='点击预测分析')
dot.edge('B', 'H', label='管理员权限进入')

# 渲染图
dot.render('/mnt/data/system_implementation_flowchart', cleanup=False)
'/mnt/data/system_implementation_flowchart.png'
