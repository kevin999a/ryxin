import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import numpy as np
import pymysql
import json
import warnings
from collections import Counter
import re
warnings.filterwarnings('ignore')

def connect_to_database():
    """连接MySQL数据库"""
    try:
        with open('db_config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        connection = pymysql.connect(
            host=config['host'],
            port=config['port'],
            user=config['user'],
            password=config['password'],
            database=config['database'],
            charset=config['charset']
        )
        if connection.open:
            print(f"成功连接到MySQL数据库 {config['database']} @ {config['host']}")
            return connection
    except Exception as e:
        print(f"连接数据库时出错: {e}")
        return None

def get_table_structure(connection, table_name='hjxf_2026'):
    """获取表结构"""
    try:
        with connection.cursor() as cursor:
            cursor.execute(f"DESCRIBE {table_name}")
            columns = cursor.fetchall()
            
            print(f"\n=== {table_name} 表结构 ===")
            print("字段名\t\t\t类型\t\t\t是否为空\t键")
            print("-" * 80)
            for col in columns:
                field = col[0]
                type_info = col[1]
                null_info = col[2]
                key_info = col[3]
                print(f"{field}\t\t{type_info}\t\t{null_info}\t\t{key_info}")
            
            return columns
    except Exception as e:
        print(f"获取表结构时出错: {e}")
        return None

def get_table_data(connection, table_name='hjxf_2026'):
    """获取表数据"""
    try:
        query = f"SELECT * FROM {table_name}"
        df = pd.read_sql(query, connection)
        print(f"\n成功获取 {len(df)} 条数据")
        return df
    except Exception as e:
        print(f"获取表数据时出错: {e}")
        return None

def analyze_data(df):
    """分析信访投诉数据"""
    if df is None or len(df) == 0:
        print("没有数据可供分析")
        return
    
    print("\n=== 数据基本信息 ===")
    print(f"数据行数: {len(df)}")
    print(f"数据列数: {len(df.columns)}")
    print(f"\n列名: {list(df.columns)}")
    
    print("\n=== 数据类型 ===")
    print(df.dtypes)
    
    print("\n=== 数据预览 (前5行) ===")
    print(df.head(5).to_string())
    
    print("\n=== 缺失值统计 ===")
    missing = df.isnull().sum()
    print(missing[missing > 0] if missing.sum() > 0 else "无缺失值")
    
    print("\n=== 按城市统计投诉数量 ===")
    if 'data_source' in df.columns:
        city_stats = df['data_source'].value_counts()
        print(city_stats)
    
    print("\n=== 按一级分类统计 ===")
    if 'primary_type' in df.columns:
        primary_stats = df['primary_type'].value_counts()
        print(primary_stats)
    
    print("\n=== 按二级分类统计 ===")
    if 'second_type' in df.columns:
        second_stats = df['second_type'].value_counts()
        print(second_stats)
    
    print("\n=== 按处理单位统计 ===")
    if 'processing_unit' in df.columns:
        unit_stats = df['processing_unit'].value_counts()
        print(unit_stats)
    
    print("\n=== 时间范围分析 ===")
    if 'processing_time' in df.columns:
        df['processing_time'] = pd.to_datetime(df['processing_time'])
        print(f"最早时间: {df['processing_time'].min()}")
        print(f"最晚时间: {df['processing_time'].max()}")
        print(f"时间跨度: {(df['processing_time'].max() - df['processing_time'].min()).days} 天")

def extract_keywords(text_list, top_n=20):
    """提取关键词"""
    all_text = ' '.join([str(text) for text in text_list if pd.notna(text)])
    
    words = re.findall(r'[\u4e00-\u9fa5]{2,}', all_text)
    word_counts = Counter(words)
    
    return word_counts.most_common(top_n)

def generate_charts(df):
    """生成分析图表"""
    if df is None or len(df) == 0:
        print("没有数据可供生成图表")
        return
    
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
    plt.rcParams['axes.unicode_minus'] = False
    
    print("\n=== 开始生成图表 ===")
    
    # 1. 按城市统计投诉数量
    if 'data_source' in df.columns:
        plt.figure(figsize=(12, 8))
        city_stats = df['data_source'].value_counts().head(15)
        colors = plt.cm.Set3(range(len(city_stats)))
        city_stats.plot(kind='bar', color=colors)
        plt.title('各城市信访投诉数量分布', fontsize=16, fontweight='bold')
        plt.xlabel('城市', fontsize=12)
        plt.ylabel('投诉数量', fontsize=12)
        plt.xticks(rotation=45, ha='right')
        plt.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        plt.savefig('city_complaints.png', dpi=300, bbox_inches='tight')
        print("✓ 城市投诉分布图已保存为 city_complaints.png")
        plt.close()
    
    # 2. 按一级分类统计
    if 'primary_type' in df.columns:
        plt.figure(figsize=(14, 8))
        primary_stats = df['primary_type'].value_counts().head(10)
        colors = plt.cm.Pastel1(range(len(primary_stats)))
        plt.pie(primary_stats, labels=primary_stats.index, autopct='%1.1f%%', 
                colors=colors, startangle=90)
        plt.title('一级分类投诉占比', fontsize=16, fontweight='bold')
        plt.axis('equal')
        plt.tight_layout()
        plt.savefig('primary_type_pie.png', dpi=300, bbox_inches='tight')
        print("✓ 一级分类饼图已保存为 primary_type_pie.png")
        plt.close()
    
    # 3. 按二级分类统计
    if 'second_type' in df.columns:
        plt.figure(figsize=(14, 8))
        second_stats = df['second_type'].value_counts().head(15)
        colors = plt.cm.Set2(range(len(second_stats)))
        second_stats.plot(kind='barh', color=colors)
        plt.title('二级分类投诉数量', fontsize=16, fontweight='bold')
        plt.xlabel('投诉数量', fontsize=12)
        plt.ylabel('二级分类', fontsize=12)
        plt.grid(axis='x', alpha=0.3)
        plt.tight_layout()
        plt.savefig('second_type_bar.png', dpi=300, bbox_inches='tight')
        print("✓ 二级分类柱状图已保存为 second_type_bar.png")
        plt.close()
    
    # 4. 按处理单位统计
    if 'processing_unit' in df.columns:
        plt.figure(figsize=(14, 8))
        unit_stats = df['processing_unit'].value_counts().head(15)
        colors = plt.cm.tab20(range(len(unit_stats)))
        unit_stats.plot(kind='bar', color=colors)
        plt.title('各处理单位处理数量', fontsize=16, fontweight='bold')
        plt.xlabel('处理单位', fontsize=12)
        plt.ylabel('处理数量', fontsize=12)
        plt.xticks(rotation=45, ha='right')
        plt.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        plt.savefig('processing_unit_bar.png', dpi=300, bbox_inches='tight')
        print("✓ 处理单位柱状图已保存为 processing_unit_bar.png")
        plt.close()
    
    # 5. 时间趋势分析
    if 'processing_time' in df.columns:
        df['processing_time'] = pd.to_datetime(df['processing_time'])
        df['date'] = df['processing_time'].dt.date
        df['month'] = df['processing_time'].dt.to_period('M')
        
        plt.figure(figsize=(16, 8))
        
        # 按日统计
        daily_counts = df.groupby('date').size()
        plt.subplot(2, 1, 1)
        daily_counts.plot(kind='line', marker='o', markersize=3, linewidth=1)
        plt.title('每日投诉数量趋势', fontsize=14, fontweight='bold')
        plt.xlabel('日期', fontsize=12)
        plt.ylabel('投诉数量', fontsize=12)
        plt.grid(True, alpha=0.3)
        
        # 按月统计
        monthly_counts = df.groupby('month').size()
        plt.subplot(2, 1, 2)
        monthly_counts.plot(kind='bar', color=plt.cm.viridis(range(len(monthly_counts))))
        plt.title('每月投诉数量统计', fontsize=14, fontweight='bold')
        plt.xlabel('月份', fontsize=12)
        plt.ylabel('投诉数量', fontsize=12)
        plt.xticks(rotation=45)
        plt.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('time_trend.png', dpi=300, bbox_inches='tight')
        print("✓ 时间趋势图已保存为 time_trend.png")
        plt.close()
    
    # 6. 问题关键词云（词频统计）
    if 'problem_info' in df.columns:
        keywords = extract_keywords(df['problem_info'], top_n=20)
        
        plt.figure(figsize=(14, 8))
        words = [item[0] for item in keywords]
        counts = [item[1] for item in keywords]
        
        colors = plt.cm.RdYlBu_r(range(len(words)))
        plt.barh(range(len(words)), counts, color=colors)
        plt.yticks(range(len(words)), words)
        plt.xlabel('出现次数', fontsize=12)
        plt.title('问题描述高频词汇TOP20', fontsize=16, fontweight='bold')
        plt.grid(axis='x', alpha=0.3)
        plt.tight_layout()
        plt.savefig('keywords_bar.png', dpi=300, bbox_inches='tight')
        print("✓ 关键词统计图已保存为 keywords_bar.png")
        plt.close()
    
    # 7. 分类交叉分析（一级分类 vs 城市）
    if 'primary_type' in df.columns and 'data_source' in df.columns:
        plt.figure(figsize=(16, 10))
        
        # 获取前5个城市和前5个一级分类
        top_cities = df['data_source'].value_counts().head(5).index
        top_types = df['primary_type'].value_counts().head(5).index
        
        # 筛选数据
        filtered_df = df[df['data_source'].isin(top_cities) & df['primary_type'].isin(top_types)]
        
        # 创建交叉表
        cross_table = pd.crosstab(filtered_df['data_source'], filtered_df['primary_type'])
        
        # 绘制热力图
        sns.heatmap(cross_table, annot=True, fmt='d', cmap='YlOrRd', cbar_kws={'label': '投诉数量'})
        plt.title('城市与一级分类交叉分析', fontsize=16, fontweight='bold')
        plt.xlabel('一级分类', fontsize=12)
        plt.ylabel('城市', fontsize=12)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig('city_type_heatmap.png', dpi=300, bbox_inches='tight')
        print("✓ 城市分类交叉热力图已保存为 city_type_heatmap.png")
        plt.close()

def generate_html_report(df):
    """生成HTML分析报告"""
    if df is None or len(df) == 0:
        print("没有数据可供生成报告")
        return
    
    print("\n=== 生成HTML报告 ===")
    
    html_template = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>信访投诉数据分析报告</title>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            body {{
                font-family: 'Microsoft YaHei', Arial, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 20px;
                min-height: 100vh;
            }}
            .container {{
                max-width: 1400px;
                margin: 0 auto;
                background-color: white;
                padding: 40px;
                border-radius: 15px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            }}
            h1 {{
                color: #333;
                text-align: center;
                margin-bottom: 10px;
                font-size: 32px;
            }}
            .subtitle {{
                text-align: center;
                color: #666;
                margin-bottom: 40px;
                font-size: 16px;
            }}
            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 20px;
                margin: 30px 0;
            }}
            .stat-card {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                border-radius: 12px;
                text-align: center;
                box-shadow: 0 4px 15px rgba(0,0,0,0.2);
                transition: transform 0.3s ease;
            }}
            .stat-card:hover {{
                transform: translateY(-5px);
            }}
            .stat-card h3 {{
                margin: 0 0 15px 0;
                font-size: 16px;
                opacity: 0.9;
            }}
            .stat-card p {{
                margin: 0;
                font-size: 36px;
                font-weight: bold;
            }}
            h2 {{
                color: #333;
                margin-top: 50px;
                margin-bottom: 20px;
                font-size: 24px;
                border-left: 4px solid #667eea;
                padding-left: 15px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin: 20px 0;
                background-color: white;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                border-radius: 8px;
                overflow: hidden;
            }}
            th, td {{
                border: 1px solid #e0e0e0;
                padding: 15px;
                text-align: left;
            }}
            th {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                font-weight: 600;
            }}
            tr:nth-child(even) {{
                background-color: #f8f9fa;
            }}
            tr:hover {{
                background-color: #e9ecef;
            }}
            .chart-container {{
                margin: 40px 0;
                text-align: center;
            }}
            .chart-container img {{
                max-width: 100%;
                height: auto;
                border-radius: 12px;
                box-shadow: 0 4px 20px rgba(0,0,0,0.15);
            }}
            .chart-container h3 {{
                color: #555;
                margin-bottom: 20px;
                font-size: 18px;
            }}
            .data-preview {{
                overflow-x: auto;
            }}
            .section {{
                background-color: #f8f9fa;
                padding: 25px;
                border-radius: 10px;
                margin: 20px 0;
            }}
            .section-title {{
                color: #667eea;
                font-size: 20px;
                font-weight: bold;
                margin-bottom: 15px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>信访投诉数据分析报告</h1>
            <p class="subtitle">基于 hjxf_2026 表的数据分析 | 生成时间: {report_time}</p>
            
            <div class="stats-grid">
                <div class="stat-card">
                    <h3>总投诉数量</h3>
                    <p>{total_records}</p>
                </div>
                <div class="stat-card">
                    <h3>涉及城市数量</h3>
                    <p>{city_count}</p>
                </div>
                <div class="stat-card">
                    <h3>一级分类数量</h3>
                    <p>{primary_type_count}</p>
                </div>
                <div class="stat-card">
                    <h3>处理单位数量</h3>
                    <p>{unit_count}</p>
                </div>
            </div>
            
            <h2>数据概览</h2>
            <div class="section">
                <div class="section-title">基本信息</div>
                <p><strong>数据时间范围:</strong> {time_range}</p>
                <p><strong>数据字段:</strong> {fields}</p>
            </div>
            
            <h2>统计图表</h2>
            
            <div class="chart-container">
                <h3>各城市信访投诉数量分布</h3>
                <img src="city_complaints.png" alt="城市投诉分布">
            </div>
            
            <div class="chart-container">
                <h3>一级分类投诉占比</h3>
                <img src="primary_type_pie.png" alt="一级分类饼图">
            </div>
            
            <div class="chart-container">
                <h3>二级分类投诉数量</h3>
                <img src="second_type_bar.png" alt="二级分类柱状图">
            </div>
            
            <div class="chart-container">
                <h3>各处理单位处理数量</h3>
                <img src="processing_unit_bar.png" alt="处理单位柱状图">
            </div>
            
            <div class="chart-container">
                <h3>时间趋势分析</h3>
                <img src="time_trend.png" alt="时间趋势">
            </div>
            
            <div class="chart-container">
                <h3>问题描述高频词汇TOP20</h3>
                <img src="keywords_bar.png" alt="关键词统计">
            </div>
            
            <div class="chart-container">
                <h3>城市与一级分类交叉分析</h3>
                <img src="city_type_heatmap.png" alt="交叉分析热力图">
            </div>
            
            <h2>详细统计</h2>
            
            <div class="section">
                <div class="section-title">按城市统计</div>
                {city_stats_table}
            </div>
            
            <div class="section">
                <div class="section-title">按一级分类统计</div>
                {primary_stats_table}
            </div>
            
            <div class="section">
                <div class="section-title">按处理单位统计</div>
                {unit_stats_table}
            </div>
            
            <div class="section">
                <div class="section-title">数据预览（前10条）</div>
                <div class="data-preview">
                    {data_preview_table}
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    # 计算统计数据
    total_records = len(df)
    city_count = df['data_source'].nunique() if 'data_source' in df.columns else 0
    primary_type_count = df['primary_type'].nunique() if 'primary_type' in df.columns else 0
    unit_count = df['processing_unit'].nunique() if 'processing_unit' in df.columns else 0
    
    # 时间范围
    if 'processing_time' in df.columns:
        df['processing_time'] = pd.to_datetime(df['processing_time'])
        time_range = f"{df['processing_time'].min().strftime('%Y-%m-%d')} 至 {df['processing_time'].max().strftime('%Y-%m-%d')}"
    else:
        time_range = "无时间数据"
    
    # 字段列表
    fields = ', '.join(df.columns.tolist())
    
    # 生成统计表格
    city_stats_table = df['data_source'].value_counts().to_frame().to_html() if 'data_source' in df.columns else "<p>无城市数据</p>"
    primary_stats_table = df['primary_type'].value_counts().to_frame().to_html() if 'primary_type' in df.columns else "<p>无一级分类数据</p>"
    unit_stats_table = df['processing_unit'].value_counts().to_frame().to_html() if 'processing_unit' in df.columns else "<p>无处理单位数据</p>"
    
    # 数据预览
    data_preview_table = df.head(10).to_html(index=False)
    
    # 填充HTML模板
    html_content = html_template.format(
        report_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        total_records=total_records,
        city_count=city_count,
        primary_type_count=primary_type_count,
        unit_count=unit_count,
        time_range=time_range,
        fields=fields,
        city_stats_table=city_stats_table,
        primary_stats_table=primary_stats_table,
        unit_stats_table=unit_stats_table,
        data_preview_table=data_preview_table
    )
    
    # 保存HTML文件
    with open('hjxf_analysis_report.html', 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print("✓ HTML分析报告已保存为 hjxf_analysis_report.html")

if __name__ == "__main__":
    print("=== 开始分析 hjxf_2026 表 ===")
    
    # 连接数据库
    connection = connect_to_database()
    
    if connection:
        try:
            # 获取表结构
            structure = get_table_structure(connection, 'hjxf_2026')
            
            # 获取表数据
            df = get_table_data(connection, 'hjxf_2026')
            
            if df is not None and len(df) > 0:
                # 分析数据
                analyze_data(df)
                
                # 生成图表
                generate_charts(df)
                
                # 生成HTML报告
                generate_html_report(df)
                
                print("\n=== 分析完成 ===")
                print("生成的文件:")
                print("- hjxf_analysis_report.html: 完整分析报告")
                print("- city_complaints.png: 城市投诉分布图")
                print("- primary_type_pie.png: 一级分类饼图")
                print("- second_type_bar.png: 二级分类柱状图")
                print("- processing_unit_bar.png: 处理单位柱状图")
                print("- time_trend.png: 时间趋势分析图")
                print("- keywords_bar.png: 关键词统计图")
                print("- city_type_heatmap.png: 城市分类交叉热力图")
            else:
                print("无法获取数据，请检查表是否存在")
                
        finally:
            connection.close()
            print("\n数据库连接已关闭")
    else:
        print("无法连接到数据库，请检查连接配置")
