import mysql.connector
import json
import sys
import traceback

def test_connection():
    try:
        print("=== 数据库连接测试 ===\n")
        
        # 读取配置
        print("1. 读取配置文件...")
        try:
            with open('db_config.json', 'r', encoding='utf-8') as f:
                config = json.load(f)
            print("   ✓ 配置文件读取成功")
            print(f"   主机: {config['host']}")
            print(f"   端口: {config['port']}")
            print(f"   数据库: {config['database']}")
            print(f"   用户: {config['user']}")
        except Exception as e:
            print(f"   ✗ 配置文件读取失败: {e}")
            return False
        
        # 尝试连接
        print("\n2. 尝试连接数据库...")
        try:
            connection = mysql.connector.connect(
                host=config['host'],
                port=config['port'],
                user=config['user'],
                password=config['password'],
                database=config['database'],
                charset=config['charset'],
                connect_timeout=10
            )
            print("   ✓ 数据库连接成功")
        except mysql.connector.Error as e:
            print(f"   ✗ 数据库连接失败: {e}")
            print(f"   错误代码: {e.errno}")
            print(f"   SQL状态: {e.sqlstate}")
            return False
        except Exception as e:
            print(f"   ✗ 连接时发生未知错误: {e}")
            traceback.print_exc()
            return False
        
        # 检查连接状态
        print("\n3. 检查连接状态...")
        if connection.is_connected():
            print("   ✓ 连接状态正常")
        else:
            print("   ✗ 连接状态异常")
            return False
        
        # 获取数据库信息
        print("\n4. 获取数据库信息...")
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()[0]
            print(f"   MySQL版本: {version}")
            
            cursor.execute("SELECT DATABASE()")
            db_name = cursor.fetchone()[0]
            print(f"   当前数据库: {db_name}")
        except Exception as e:
            print(f"   ✗ 获取数据库信息失败: {e}")
            return False
        
        # 列出所有表
        print("\n5. 列出所有表...")
        try:
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            print(f"   共找到 {len(tables)} 个表:")
            for i, table in enumerate(tables, 1):
                print(f"     {i}. {table[0]}")
        except Exception as e:
            print(f"   ✗ 列出表失败: {e}")
            return False
        
        # 检查hjxf_2026表
        print("\n6. 检查 hjxf_2026 表...")
        table_exists = any('hjxf_2026' in table for table in tables)
        if table_exists:
            print("   ✓ 找到 hjxf_2026 表")
            
            # 获取表结构
            try:
                cursor.execute("DESCRIBE hjxf_2026")
                columns = cursor.fetchall()
                print(f"\n   表结构 ({len(columns)} 个字段):")
                for col in columns:
                    print(f"     - {col[0]:20s} {col[1]:20s} NULL:{col[2]:5s} KEY:{col[3]:5s}")
            except Exception as e:
                print(f"   ✗ 获取表结构失败: {e}")
                return False
            
            # 获取数据行数
            try:
                cursor.execute("SELECT COUNT(*) FROM hjxf_2026")
                count = cursor.fetchone()[0]
                print(f"\n   数据行数: {count}")
            except Exception as e:
                print(f"   ✗ 获取数据行数失败: {e}")
                return False
            
            # 预览数据
            try:
                cursor.execute("SELECT * FROM hjxf_2026 LIMIT 3")
                rows = cursor.fetchall()
                print(f"\n   前3条数据预览:")
                for i, row in enumerate(rows, 1):
                    print(f"     行{i}: {row}")
            except Exception as e:
                print(f"   ✗ 获取数据预览失败: {e}")
                return False
        else:
            print("   ✗ 未找到 hjxf_2026 表")
            return False
        
        # 关闭连接
        print("\n7. 关闭连接...")
        cursor.close()
        connection.close()
        print("   ✓ 连接已关闭")
        
        print("\n=== 测试完成 ===")
        print("✓ 所有测试通过！数据库连接正常。")
        return True
        
    except Exception as e:
        print(f"\n✗ 测试过程中发生错误: {e}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)
