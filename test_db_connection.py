import mysql.connector
import json
from mysql.connector import Error

try:
    with open('db_config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    print(f"尝试连接到数据库: {config['database']} @ {config['host']}:{config['port']}")
    print(f"用户名: {config['user']}")
    
    connection = mysql.connector.connect(
        host=config['host'],
        port=config['port'],
        user=config['user'],
        password=config['password'],
        database=config['database'],
        charset=config['charset']
    )
    
    if connection.is_connected():
        print("✓ 数据库连接成功！")
        
        cursor = connection.cursor()
        
        # 检查表是否存在
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"\n数据库中的表: {[table[0] for table in tables]}")
        
        # 检查hjxf_2026表是否存在
        table_exists = any('hjxf_2026' in table for table in tables)
        if table_exists:
            print("\n✓ 找到 hjxf_2026 表")
            
            # 获取表结构
            cursor.execute("DESCRIBE hjxf_2026")
            columns = cursor.fetchall()
            print(f"\n表结构 ({len(columns)} 个字段):")
            for col in columns:
                print(f"  - {col[0]}: {col[1]}")
            
            # 获取数据行数
            cursor.execute("SELECT COUNT(*) FROM hjxf_2026")
            count = cursor.fetchone()[0]
            print(f"\n数据行数: {count}")
            
            # 预览前5条数据
            cursor.execute("SELECT * FROM hjxf_2026 LIMIT 5")
            rows = cursor.fetchall()
            print(f"\n前5条数据:")
            for i, row in enumerate(rows, 1):
                print(f"  行{i}: {row}")
        else:
            print("\n✗ 未找到 hjxf_2026 表")
        
        cursor.close()
        connection.close()
        print("\n数据库连接已关闭")
        
except Error as e:
    print(f"\n✗ 数据库连接失败: {e}")
except FileNotFoundError:
    print("✗ 未找到 db_config.json 配置文件")
except Exception as e:
    print(f"\n✗ 发生错误: {e}")
