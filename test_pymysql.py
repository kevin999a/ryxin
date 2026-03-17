import pymysql
import json
import sys

def test_pymysql_connection():
    """使用pymysql测试数据库连接"""
    try:
        print("=== 使用PyMySQL测试数据库连接 ===\n")
        
        # 读取配置
        print("1. 读取配置文件...")
        with open('db_config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        print("   ✓ 配置文件读取成功")
        print(f"   主机: {config['host']}")
        print(f"   端口: {config['port']}")
        print(f"   数据库: {config['database']}")
        
        # 连接数据库
        print("\n2. 连接数据库...")
        connection = pymysql.connect(
            host=config['host'],
            port=config['port'],
            user=config['user'],
            password=config['password'],
            database=config['database'],
            charset=config['charset'],
            cursorclass=pymysql.cursors.DictCursor
        )
        print("   ✓ 数据库连接成功")
        
        # 获取数据库信息
        print("\n3. 获取数据库信息...")
        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f"   MySQL版本: {version['VERSION()']}")
            
            cursor.execute("SELECT DATABASE()")
            db_name = cursor.fetchone()
            print(f"   当前数据库: {db_name['DATABASE()']}")
        
        # 列出所有表
        print("\n4. 列出所有表...")
        with connection.cursor() as cursor:
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            print(f"   共找到 {len(tables)} 个表:")
            for i, table in enumerate(tables, 1):
                table_name = list(table.values())[0]
                print(f"     {i}. {table_name}")
        
        # 检查hjxf_2026表
        print("\n5. 检查 hjxf_2026 表...")
        table_exists = any('hjxf_2026' in str(table.values()) for table in tables)
        
        if table_exists:
            print("   ✓ 找到 hjxf_2026 表")
            
            # 获取表结构
            with connection.cursor() as cursor:
                cursor.execute("DESCRIBE hjxf_2026")
                columns = cursor.fetchall()
                print(f"\n   表结构 ({len(columns)} 个字段):")
                for col in columns:
                    print(f"     - {col['Field']:20s} {col['Type']:20s} NULL:{col['Null']:5s} KEY:{col['Key']:5s}")
                
                # 获取数据行数
                cursor.execute("SELECT COUNT(*) as count FROM hjxf_2026")
                count = cursor.fetchone()
                print(f"\n   数据行数: {count['count']}")
                
                # 预览数据
                cursor.execute("SELECT * FROM hjxf_2026 LIMIT 3")
                rows = cursor.fetchall()
                print(f"\n   前3条数据预览:")
                for i, row in enumerate(rows, 1):
                    print(f"     行{i}: {row}")
        else:
            print("   ✗ 未找到 hjxf_2026 表")
            return False
        
        # 关闭连接
        print("\n6. 关闭连接...")
        connection.close()
        print("   ✓ 连接已关闭")
        
        print("\n=== 测试完成 ===")
        print("✓ 所有测试通过！数据库连接正常。")
        return True
        
    except pymysql.Error as e:
        print(f"\n✗ 数据库错误: {e}")
        print(f"   错误代码: {e.args[0]}")
        return False
    except Exception as e:
        print(f"\n✗ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_pymysql_connection()
    sys.exit(0 if success else 1)
