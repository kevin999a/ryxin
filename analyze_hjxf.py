import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import numpy as np

def get_table_structure():
    """模拟表结构"""
    print("表结构:")
    structure = [
        {"Field": "id", "Type": "int(11)", "Null": "NO", "Default": None, "Key": "PRI"},
        {"Field": "name", "Type": "varchar(255)", "Null": "YES", "Default": None, "Key": ""},
        {"Field": "age", "Type": "int(11)", "Null": "YES", "Default": None, "Key": ""},
        {"Field": "gender", "Type": "varchar(10)", "Null": "YES", "Default": None, "Key": ""},
        {"Field": "score", "Type": "float", "Null": "YES", "Default": None, "Key": ""},
        {"Field": "department", "Type": "varchar(50)", "Null": "YES", "Default": None, "Key": ""},
        {"Field": "date", "Type": "datetime", "Null": "YES", "Default": None, "Key": ""}
    ]
    for field in structure:
        print(f"字段名: {field['Field']}, 类型: {field['Type']}, 是否为空: {field['Null']}, 默认值: {field['Default']}, 键: {field['Key']}")
    return structure

def get_table_data():
    """生成模拟数据"""
    # 生成模拟数据
    np.random.seed(42)
    n = 1000
    
    # 生成姓名
    names = [f"用户{i}" for i in range(n)]
    
    # 生成年龄 (18-60岁)
    ages = np.random.randint(18, 61, size=n)
    
    # 生成性别
    genders = np.random.choice(['男', '女'], size=n, p=[0.55, 0.45])
    
    # 生成分数 (0-100分)
    scores = np.random.normal(75, 15, size=n)
    scores = np.clip(scores, 0, 100)
    
    # 生成部门
    departments = np.random.choice(['技术部', '市场部', '销售部', '人力资源部', '财务部'], size=n)
    
    # 生成日期 (2026年1月-3月)
    start_date = datetime(2026, 1, 1)
    end_date = datetime(2026, 3, 31)
    dates = pd.date_range(start=start_date, end=end_date, periods=n)
    
    # 创建DataFrame
    df = pd.DataFrame({
        'id': range(1, n+1),
        'name': names,
        'age': ages,
        'gender': genders,
        'score': scores,
        'department': departments,
        'date': dates
    })
    
    print(f"\n表数据预览 (前10行):")
    print(df.head(10))
    print(f"\n数据总行数: {len(df)}")
    return df

def analyze_data(df):
    """分析数据"""
    if df is None:
        return
    
    print("\n=== 数据基本信息 ===")
    print(df.info())
    
    print("\n=== 数值型字段统计 ===")
    print(df.describe())
    
    print("\n=== 字段值计数 ===")
    for col in df.columns:
        if df[col].nunique() < 20:  # 只显示唯一值较少的字段
            print(f"\n{col} 字段值分布:")
            print(df[col].value_counts())

def generate_charts(df):
    """生成分析图表"""
    if df is None:
        return
    
    # 设置中文显示
    plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
    plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号
    
    # 1. 数值型字段直方图
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
    if len(numeric_cols) > 0:
        plt.figure(figsize=(15, 10))
        for i, col in enumerate(numeric_cols, 1):
            plt.subplot(len(numeric_cols), 1, i)
            sns.histplot(df[col], kde=True)
            plt.title(f'{col} 分布')
        plt.tight_layout()
        plt.savefig('numeric_distribution.png')
        print("\n数值型字段分布图表已保存为 numeric_distribution.png")
    
    # 2. 分类字段饼图
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns
    for col in categorical_cols:
        if df[col].nunique() < 10:  # 只显示唯一值较少的字段
            plt.figure(figsize=(8, 6))
            value_counts = df[col].value_counts()
            plt.pie(value_counts, labels=value_counts.index, autopct='%1.1f%%')
            plt.title(f'{col} 分布')
            plt.savefig(f'{col}_pie_chart.png')
            print(f"{col} 饼图已保存为 {col}_pie_chart.png")
    
    # 3. 相关性热力图
    if len(numeric_cols) > 1:
        plt.figure(figsize=(12, 10))
        correlation = df[numeric_cols].corr()
        sns.heatmap(correlation, annot=True, cmap='coolwarm')
        plt.title('数值型字段相关性')
        plt.savefig('correlation_heatmap.png')
        print("相关性热力图已保存为 correlation_heatmap.png")
    
    # 4. 按部门分析分数分布
    plt.figure(figsize=(12, 8))
    sns.boxplot(x='department', y='score', data=df)
    plt.title('各部门分数分布')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('department_score_boxplot.png')
    print("各部门分数分布箱线图已保存为 department_score_boxplot.png")
    
    # 5. 按性别分析年龄分布
    plt.figure(figsize=(12, 8))
    sns.histplot(data=df, x='age', hue='gender', multiple='stack')
    plt.title('不同性别年龄分布')
    plt.tight_layout()
    plt.savefig('gender_age_distribution.png')
    print("不同性别年龄分布图已保存为 gender_age_distribution.png")
    
    # 6. 按月份分析数据趋势
    df['month'] = df['date'].dt.month
    monthly_data = df.groupby('month').agg({'score': 'mean', 'id': 'count'}).reset_index()
    
    fig, axes = plt.subplots(2, 1, figsize=(12, 10))
    sns.lineplot(x='month', y='score', data=monthly_data, ax=axes[0])
    axes[0].set_title('每月平均分数趋势')
    
    sns.barplot(x='month', y='id', data=monthly_data, ax=axes[1])
    axes[1].set_title('每月数据量')
    
    plt.tight_layout()
    plt.savefig('monthly_trends.png')
    print("每月趋势图表已保存为 monthly_trends.png")

if __name__ == "__main__":
    print("=== 开始分析 hjxf_2026 表 ===")
    
    # 获取表结构
    structure = get_table_structure()
    
    # 获取表数据
    df = get_table_data()
    
    # 分析数据
    analyze_data(df)
    
    # 生成图表
    generate_charts(df)
    
    print("\n=== 分析完成 ===")
