import time
import base64
import hmac
import hashlib
import json
import websocket
import ssl
from datetime import datetime


class XFYunAuthTester:
    def __init__(self, appid, api_key, api_secret):
        self.appid = appid
        self.api_key = api_key
        self.api_secret = api_secret
        self.host = "iat-api.xfyun.cn"
        self.path = "/v2/iat"
        self.ws_url = f"wss://{self.host}{self.path}"

    def generate_auth_headers(self):
        """生成认证headers"""
        # 生成GMT时间
        date = time.strftime("%a, %d %b %Y %H:%M:%S GMT", time.gmtime())

        print("\n" + "=" * 60)
        print("🔧 生成认证信息")
        print("=" * 60)
        print(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"GMT时间: {date}")
        print(f"Host: {self.host}")
        print(f"Path: {self.path}")

        # 构造签名原始字符串
        signature_origin = f"host: {self.host}\ndate: {date}\nGET {self.path} HTTP/1.1"
        print(f"\n📝 签名原始字符串:")
        print("-" * 40)
        print(signature_origin)
        print("-" * 40)

        # 计算HMAC-SHA256签名
        try:
            signature_sha = hmac.new(
                self.api_secret.encode('utf-8'),
                signature_origin.encode('utf-8'),
                digestmod=hashlib.sha256
            ).digest()
            signature = base64.b64encode(signature_sha).decode('utf-8')
            print(f"🔐 计算得到的签名: {signature[:50]}...")
        except Exception as error:
            print(f"❌ 签名计算失败: {error}")
            return None

        # 构造Authorization原始字符串
        authorization_origin = (
            f'api_key="{self.api_key}", '
            f'algorithm="hmac-sha256", '
            f'headers="host date request-line", '
            f'signature="{signature}"'
        )
        print(f"\n📄 Authorization原始字符串:")
        print("-" * 40)
        print(authorization_origin)
        print("-" * 40)

        # Base64编码
        try:
            authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')
            print(f"🔐 Base64编码后的Authorization: {authorization[:50]}...")
        except Exception as error:
            print(f"❌ Base64编码失败: {error}")
            return None

        # 构造headers列表
        headers = [
            f"Authorization: {authorization}",
            f"Date: {date}",
            f"Host: {self.host}",
            f"Connection: Upgrade",
            f"Upgrade: websocket",
            f"Sec-WebSocket-Key: {base64.b64encode('WebSocketTest123'.encode()).decode()}",
            f"Sec-WebSocket-Version: 13"
        ]

        print("\n📨 最终请求头:")
        print("-" * 40)
        for header in headers:
            print(header)
        print("=" * 60)

        return headers

    def create_handshake_frame(self):
        """创建握手帧数据"""
        return {
            "common": {
                "app_id": self.appid
            },
            "business": {
                "language": "zh_cn",
                "domain": "iat",
                "accent": "mandarin",
                "vad_eos": 5000,
                "dwa": "wpgs",
                "ptt": 1,
                "rlang": "zh-cn",
                "vinfo": 1,
                "nunum": 0,
                "speex_size": 70,
                "nbest": 1,
                "wbest": 1
            },
            "data": {
                "status": 0,
                "format": "audio/L16;rate=16000",
                "encoding": "raw",
                "audio": ""  # 空数据表示握手帧
            }
        }

    def test_handshake(self):
        """测试WebSocket握手连接"""
        print("\n" + "=" * 60)
        print("🚀 开始WebSocket握手测试")
        print("=" * 60)

        # 生成认证headers
        headers = self.generate_auth_headers()
        if not headers:
            print("❌ 无法生成认证头，测试终止")
            return False

        # 打印连接信息
        print(f"\n🌐 连接信息:")
        print(f"WebSocket URL: {self.ws_url}")
        print(f"APPID: {self.appid}")
        print(f"API Key: {self.api_key[:8]}...{self.api_key[-8:]}")
        print(f"API Secret: {self.api_secret[:8]}...{self.api_secret[-8:]}")

        # 创建握手帧
        handshake_frame = self.create_handshake_frame()
        print(f"\n📦 握手帧数据:")
        print(json.dumps(handshake_frame, indent=2, ensure_ascii=False))

        # WebSocket事件回调
        def on_open(websocket_app):
            print("\n" + "=" * 60)
            print("✅ WebSocket连接已建立")
            print("=" * 60)

            # 发送握手帧
            try:
                websocket_app.send(json.dumps(handshake_frame))
                print("📤 已发送握手帧")
                print("等待服务器响应...")
            except Exception as error:
                print(f"❌ 发送握手帧失败: {error}")
                websocket_app.close()

        def on_message(_, message):
            print("\n" + "=" * 60)
            print("📥 收到服务器响应:")
            print("=" * 60)
            try:
                response = json.loads(message)
                print(f"响应类型: {response.get('type', 'unknown')}")
                print(f"响应代码: {response.get('code', 'N/A')}")
                print(f"响应消息: {response.get('message', 'N/A')}")

                if response.get('code') == 0:
                    print("\n🎉 握手成功！服务已就绪，可以发送音频数据")
                else:
                    print(f"\n⚠️ 服务器返回错误代码: {response.get('code')}")

                # 如果有sid，显示会话ID
                if 'sid' in response:
                    print(f"会话ID: {response['sid']}")

            except json.JSONDecodeError:
                print(f"原始响应: {message}")
            except Exception as error:
                print(f"❌ 处理响应时出错: {error}")

            # 测试完成后关闭连接
            print("\n🔌 测试完成，关闭连接")
            websocket_app_instance.close()

        def on_error(_, error):
            print("\n" + "=" * 60)
            print("❌ WebSocket错误:")
            print("=" * 60)
            print(f"错误信息: {error}")

            # 如果是HTTP错误，尝试获取更多信息
            if hasattr(error, 'status_code'):
                print(f"HTTP状态码: {error.status_code}")
            if hasattr(error, 'args') and len(error.args) > 1:
                print(f"错误详情: {error.args[1]}")

        def on_close(_, close_status_code, close_msg):
            print("\n" + "=" * 60)
            print("🔌 WebSocket连接已关闭")
            print("=" * 60)
            if close_status_code or close_msg:
                print(f"关闭代码: {close_status_code}")
                print(f"关闭消息: {close_msg}")

        def on_ping(_, ping_data):
            """处理ping消息"""
            _ = ping_data  # 明确表示不使用参数
            print("💓 收到Ping帧")

        def on_pong(_, pong_data):
            """处理pong消息"""
            _ = pong_data  # 明确表示不使用参数
            print("💓 收到Pong帧")

        # 创建WebSocket连接
        print("\n" + "=" * 60)
        print("🔗 正在建立WebSocket连接...")
        print("=" * 60)

        try:
            websocket_app_instance = websocket.WebSocketApp(
                self.ws_url,
                header=headers,
                on_open=on_open,
                on_message=on_message,
                on_error=on_error,
                on_close=on_close,
                on_ping=on_ping,
                on_pong=on_pong
            )

            # 运行WebSocket
            websocket_app_instance.run_forever(
                sslopt={
                    "cert_reqs": ssl.CERT_NONE,
                    "check_hostname": False
                },
                ping_interval=10,
                ping_timeout=5
            )

            return True

        except Exception as error:
            print(f"\n❌ 连接失败: {error}")
            return False

    def test_http_auth(self):
        """测试HTTP认证（不建立WebSocket连接）"""
        print("\n" + "=" * 60)
        print("🌐 测试HTTP基础认证")
        print("=" * 60)

        import requests

        headers = self.generate_auth_headers()
        if not headers:
            return False

        # 将headers列表转换为字典
        headers_dict = {}
        for header in headers:
            if ': ' in header:
                key, value = header.split(': ', 1)
                headers_dict[key] = value

        try:
            # 发送HTTP GET请求测试认证
            response = requests.get(
                f"https://{self.host}{self.path}",
                headers=headers_dict,
                timeout=10
            )

            print(f"\n📊 HTTP响应状态: {response.status_code}")
            print(f"响应头: {dict(response.headers)}")
            print(f"响应体: {response.text}")

            if response.status_code == 101:
                print("✅ HTTP认证成功（101 Switching Protocols）")
                return True
            elif response.status_code == 200:
                print("ℹ️  HTTP认证返回200，但这不是WebSocket握手期望的101")
                return False
            elif response.status_code == 401:
                print("❌ HTTP认证失败：未授权")
                print("可能原因：")
                print("1. API Key 或 APISecret 错误")
                print("2. 时间不同步（检查系统时间）")
                print("3. 签名计算错误")
                return False
            else:
                print(f"⚠️  非预期HTTP状态码: {response.status_code}")
                return False

        except requests.exceptions.RequestException as error:
            print(f"❌ HTTP请求失败: {error}")
            return False


def main():
    """主函数"""
    print("🎤 讯飞语音听写WebSocket握手测试工具")
    print("=" * 60)

    # 配置信息 - 请在这里填写您的凭证
    APPID = "a545c706"
    API_KEY = "6ef55f8d4e8b9693df6ddaf38021b8b9"
    API_SECRET = "NzAyMTJiNTFmNWY1ODI3YjNiMWFiMzQ4"

    # 验证凭证格式
    print("🔍 验证凭证格式...")
    if not APPID or len(APPID) < 8:
        print("⚠️  APPID格式可能不正确")
    if not API_KEY or len(API_KEY) != 32:
        print("⚠️  API Key应为32位十六进制字符串")
    if not API_SECRET or len(API_SECRET) != 32:
        print("⚠️  API Secret应为32位十六进制字符串")

    # 创建测试器
    tester = XFYunAuthTester(APPID, API_KEY, API_SECRET)

    # 测试模式选择
    print("\n🔧 测试模式:")
    print("1. 完整WebSocket握手测试")
    print("2. 仅HTTP认证测试")

    try:
        choice = input("请选择测试模式 (1 或 2): ").strip()

        if choice == "1":
            print("\n" + "=" * 60)
            print("🚀 开始完整WebSocket握手测试")
            print("=" * 60)
            success = tester.test_handshake()

            if success:
                print("\n🎉 测试完成！如果看到服务器成功响应，说明握手成功")
            else:
                print("\n❌ 测试失败，请检查错误信息")

        elif choice == "2":
            print("\n" + "=" * 60)
            print("🌐 开始HTTP认证测试")
            print("=" * 60)
            tester.test_http_auth()
        else:
            print("❌ 无效选择，退出")

    except KeyboardInterrupt:
        print("\n\n⏹️ 用户中断测试")
    except Exception as error:
        print(f"\n❌ 测试过程中出错: {error}")


if __name__ == "__main__":
    # 添加异常处理
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 程序被用户中断")
    except Exception as error:
        print(f"\n❌ 程序执行出错: {error}")
        import traceback
        traceback.print_exc()