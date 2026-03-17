import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import numpy as np
import mysql.connector
from mysql.connector import Error
import warnings
import json
warnings.filterwarnings('ignore')

def connect_to_database():
    """连接MySQL数据库"""
    try:
        with open('db_config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        connection = mysql.connector.connect(
            host=config['host'],
            port=config['port'],
            user=config['user'],
            password=config['password'],
            database=config['database'],
            charset=config['charset']
        )
        if connection.is_connected():
            print(f"成功连接到MySQL数据库 {config['database']} @ {config['host']}")
            return connection
    except Error as e:
        print(f"连接数据库时出错: {e}")
        return None
    except FileNotFoundError:
        print("未找到db_config.json配置文件")
        return None

def get_table_structure(connection, table_name='hjxf_2026'):
    """获取表结构"""
    try:
        cursor = connection.cursor()
        cursor.execute(f"DESCRIBE {table_name}")
        columns = cursor.fetchall()
        
        print(f"\n=== {table_name} 表结构 ===")
        print("字段名\t\t类型\t\t\t是否为空\t键\t默认值")
        print("-" * 80)
        for col in columns:
            field = col[0]
            type_info = col[1]
            null_info = col[2]
            key_info = col[3]
            default = col[4]
            print(f"{field}\t\t{type_info}\t\t{null_info}\t\t{key_info}\t{default}")
        
        cursor.close()
        return columns
    except Error as e:
        print(f"获取表结构时出错: {e}")
        return None

def get_table_data(connection, table_name='hjxf_2026', limit=None):
    """获取表数据"""
    try:
        query = f"SELECT * FROM {table_name}"
        if limit:
            query += f" LIMIT {limit}"
        
        df = pd.read_sql(query, connection)
        print(f"\n成功获取 {len(df)} 条数据")
        return df
    except Error as e:
        print(f"获取表数据时出错: {e}")
        return None

def analyze_data(df):
    """分析数据"""
    if df is None or len(df) == 0:
        print("没有数据可供分析")
        return
    
    print("\n=== 数据基本信息 ===")
    print(f"数据行数: {len(df)}")
    print(f"数据列数: {len(df.columns)}")
    print(f"\n列名: {list(df.columns)}")
    
    print("\n=== 数据类型 ===")
    print(df.dtypes)
    
    print("\n=== 数据预览 (前10行) ===")
    print(df.head(10))
    
    print("\n=== 缺失值统计 ===")
    missing = df.isnull().sum()
    print(missing[missing > 0] if missing.sum() > 0 else "无缺失值")
    
    print("\n=== 数值型字段统计 ===")
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 0:
        print(df[numeric_cols].describe())
    
    print("\n=== 分类字段统计 ===")
    categorical_cols = df.select_dtypes(include=['object']).columns
    for col in categorical_cols:
        print(f"\n{col} 字段值分布 (前20个):")
        print(df[col].value_counts().head(20))

def generate_charts(df):
    """生成分析图表"""
    if df is None or len(df) == 0:
        print("没有数据可供生成图表")
        return
    
    # 设置中文显示
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
    plt.rcParams['axes.unicode_minus'] = False
    
    # 1. 数值型字段分布图
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 0:
        plt.figure(figsize=(15, 10))
        for i, col in enumerate(numeric_cols[:6], 1):  # 最多显示6个数值字段
            plt.subplot(2, 3, i)
            sns.histplot(df[col].dropna(), kde=True)
            plt.title(f'{col} 分布')
        plt.tight_layout()
        plt.savefig('numeric_distribution.png', dpi=300, bbox_inches='tight')
        print("数值型字段分布图表已保存为 numeric_distribution.png")
    
    # 2. 分类字段饼图
    categorical_cols = df.select_dtypes(include=['object']).columns
    for col in categorical_cols:
        if df[col].nunique() < 15:  # 只显示唯一值较少的字段
            plt.figure(figsize=(10, 8))
            value_counts = df[col].value_counts().head(10)
            plt.pie(value_counts, labels=value_counts.index, autopct='%1.1f%%')
            plt.title(f'{col} 分布 (前10)', fontsize=14)
            plt.savefig(f'{col}_pie_chart.png', dpi=300, bbox_inches='tight')
            print(f"{col} 饼图已保存为 {col}_pie_chart.png")
            plt.close()
    
    # 3. 相关性热力图
    if len(numeric_cols) > 1:
        plt.figure(figsize=(12, 10))
        correlation = df[numeric_cols].corr()
        sns.heatmap(correlation, annot=True, cmap='coolwarm', center=0, 
                    square=True, linewidths=1, cbar_kws={"shrink": 0.8})
        plt.title('数值型字段相关性分析', fontsize=16)
        plt.savefig('correlation_heatmap.png', dpi=300, bbox_inches='tight')
        print("相关性热力图已保存为 correlation_heatmap.png")
        plt.close()
    
    # 4. 时间序列分析（如果有日期字段）
    date_cols = df.select_dtypes(include=['datetime64']).columns
    if len(date_cols) > 0:
        date_col = date_cols[0]
        df['month'] = df[date_col].dt.month
        df['year'] = df[date_col].dt.year
        
        plt.figure(figsize=(15, 10))
        
        # 按月统计数据量
        monthly_counts = df.groupby(['year', 'month']).size().reset_index(name='count')
        monthly_counts['date'] = pd.to_datetime(monthly_counts['year'].astype(str) + '-' + monthly_counts['month'].astype(str) + '-01')
        
        plt.subplot(2, 1, 1)
        plt.plot(monthly_counts['date'], monthly_counts['count'], marker='o', linewidth=2)
        plt.title('每月信访投诉数量趋势', fontsize=14)
        plt.xlabel('日期', fontsize=12)
        plt.ylabel('数量', fontsize=12)
        plt.grid(True, alpha=0.3)
        
        # 按月统计数值字段（如果有）
        if len(numeric_cols) > 0:
            plt.subplot(2, 1, 2)
            numeric_col = numeric_cols[0]
            monthly_avg = df.groupby(['year', 'month'])[numeric_col].mean().reset_index()
            monthly_avg['date'] = pd.to_datetime(monthly_avg['year'].astype(str) + '-' + monthly_avg['month'].astype(str) + '-01')
            plt.plot(monthly_avg['date'], monthly_avg[numeric_col], marker='s', linewidth=2, color='orange')
            plt.title(f'每月{numeric_col}平均值趋势', fontsize=14)
            plt.xlabel('日期', fontsize=12)
            plt.ylabel(f'{numeric_col}平均值', fontsize=12)
            plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('monthly_trends.png', dpi=300, bbox_inches='tight')
        print("每月趋势图表已保存为 monthly_trends.png")
        plt.close()

def generate_html_report(df):
    """生成HTML报告"""
    if df is None or len(df) == 0:
        print("没有数据可供生成报告")
        return
    
    html_content = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>信访投诉数据分析报告</title>
        <style>
            body {
                font-family: 'Microsoft YaHei', Arial, sans-serif;
                margin: 0;
                padding: 20px;
                background-color: #f5f5f5;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background-color: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            h1 {
                color: #333;
                text-align: center;
                border-bottom: 3px solid #4CAF50;
                padding-bottom: 10px;
            }
            h2 {
                color: #555;
                margin-top: 30px;
            }
            .stats-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin: 20px 0;
            }
            .stat-card {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 8px;
                text-align: center;
            }
            .stat-card h3 {
                margin: 0 0 10px 0;
                font-size: 14px;
            }
            .stat-card p {
                margin: 0;
                font-size: 28px;
                font-weight: bold;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin: 20px 0;
            }
            th, td {
                border: 1px solid #ddd;
                padding: 12px;
                text-align: left;
            }
            th {
                background-color: #4CAF50;
                color: white;
            }
            tr:nth-child(even) {
                background-color: #f2f2f2;
            }
            .chart-container {
                margin: 30px 0;
                text-align: center;
            }
            .chart-container img {
                max-width: 100%;
                height: auto;
                border-radius: 8px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }
            .data-preview {
                overflow-x: auto;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>信访投诉数据分析报告</h1>
            
            <h2>数据概览</h2>
            <div class="stats-grid">
                <div class="stat-card">
                    <h3>总记录数</h3>
                    <p>{total_records}</p>
                </div>
                <div class="stat-card">
                    <h3>字段数量</h3>
                    <p>{total_columns}</p>
                </div>
                <div class="stat-card">
                    <h3>缺失值数量</h3>
                    <p>{missing_values}</p>
                </div>
            </div>
            
            <h2>数据预览（前10条）</h2>
            <div class="data-preview">
                {data_preview_table}
            </div>
            
            <h2>统计图表</h2>
            <div class="chart-container">
                <h3>数值型字段分布</h3>
                <img src="numeric_distribution.png" alt="数值型字段分布">
            </div>
            
            <div class="chart-container">
                <h3>相关性分析</h3>
                <img src="correlation_heatmap.png" alt="相关性热力图">
            </div>
            
            <div class="chart-container">
                <h3>时间趋势分析</h3>
                <img src="monthly_trends.png" alt="时间趋势">
            </div>
            
            <h2>数值字段统计</h2>
            {numeric_stats_table}
            
            <h2>分类字段统计</h2>
            {categorical_stats}
        </div>
    </body>
    </html>
    """
    
    # 计算统计数据
    total_records = len(df)
    total_columns = len(df.columns)
    missing_values = df.isnull().sum().sum()
    
    # 生成数据预览表
    data_preview_table = df.head(10).to_html(index=False, classes='data-table')
    
    # 生成数值字段统计表
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 0:
        numeric_stats_table = df[numeric_cols].describe().to_html(classes='stats-table')
    else:
        numeric_stats_table = "<p>无数值型字段</p>"
    
    # 生成分类字段统计
    categorical_cols = df.select_dtypes(include=['object']).columns
    categorical_stats = ""
    for col in categorical_cols:
        if df[col].nunique() < 20:
            categorical_stats += f"<h3>{col} 分布</h3>"
            categorical_stats += df[col].value_counts().head(10).to_frame().to_html()
            categorical_stats += "<br>"
    
    # 填充HTML模板
    html_content = html_content.format(
        total_records=total_records,
        total_columns=total_columns,
        missing_values=missing_values,
        data_preview_table=data_preview_table,
        numeric_stats_table=numeric_stats_table,
        categorical_stats=categorical_stats
    )
    
    # 保存HTML文件
    with open('hjxf_analysis_report.html', 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print("HTML分析报告已保存为 hjxf_analysis_report.html")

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
                print("- numeric_distribution.png: 数值型字段分布图")
                print("- correlation_heatmap.png: 相关性热力图")
                print("- monthly_trends.png: 时间趋势分析图")
            else:
                print("无法获取数据，请检查表是否存在")
                
        finally:
            connection.close()
            print("\n数据库连接已关闭")
    else:
        print("无法连接到数据库，请检查连接配置")
