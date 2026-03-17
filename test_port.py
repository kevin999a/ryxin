import socket
import json

def test_mysql_port(host, port):
    """测试MySQL端口是否开放"""
    try:
        print(f"测试 {host}:{port} 端口连接...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex((host, port))
        sock.close()
        
        if result == 0:
            print(f"✓ 端口 {port} 开放")
            return True
        else:
            print(f"✗ 端口 {port} 关闭或无法连接")
            return False
    except Exception as e:
        print(f"✗ 端口测试失败: {e}")
        return False

if __name__ == "__main__":
    try:
        with open('db_config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        print("=== MySQL端口连接测试 ===\n")
        success = test_mysql_port(config['host'], config['port'])
        
        if success:
            print("\n✓ 端口连接成功，可以尝试连接MySQL数据库")
        else:
            print("\n✗ 端口连接失败，请检查:")
            print("  1. MySQL服务是否启动")
            print("  2. 防火墙是否允许3306端口")
            print("  3. MySQL是否监听在正确的地址上")
    except Exception as e:
        print(f"配置文件读取失败: {e}")
