import time
import json
import base64
import hmac
import hashlib
import ssl
import websocket
import pyaudio
import threading

class XFYunClient:
    def __init__(self, appid: str, api_key: str, api_secret: str):
        self.appid = appid
        self.api_key = api_key
        self.api_secret = api_secret
        self.ws_url = "wss://iat-api.xfyun.cn/v2/iat"
        self.ws = None
        self.connected = False

        self.rate = 16000
        self.channels = 1
        self.format = pyaudio.paInt16
        self.chunk = 4000

        self.audio = pyaudio.PyAudio()
        self.stop_audio_flag = threading.Event()

    def _create_auth_headers(self):
        host = "iat-api.xfyun.cn"
        date = time.strftime("%a, %d %b %Y %H:%M:%S GMT", time.gmtime())

        # 构造签名字符串
        signature_origin = f"host: {host}\ndate: {date}\nGET /v2/iat HTTP/1.1"
        signature_sha = hmac.new(self.api_secret.encode('utf-8'),
                                 signature_origin.encode('utf-8'),
                                 digestmod=hashlib.sha256).digest()
        signature = base64.b64encode(signature_sha).decode('utf-8')

        # 构造 authorization
        authorization_origin = (
            f'api_key="{self.api_key}", algorithm="hmac-sha256", '
            f'headers="host date request-line", signature="{signature}"'
        )
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')

        # 注意这里返回的是列表形式的 header 字符串
        headers = [
            f"Authorization: {authorization}",
            f"Date: {date}",
            f"Host: {host}"
        ]
        return headers

    def connect(self):
        headers = self._create_auth_headers()

        def on_open(ws):
            self.connected = True
            print("🔌 WebSocket 已连接")
            threading.Thread(target=self._audio_loop, daemon=True).start()

        def on_message(ws, message):
            data = json.loads(message)
            if "data" in data and "result" in data["data"]:
                words = []
                for ws_block in data["data"]["result"].get("ws", []):
                    for cw in ws_block.get("cw", []):
                        words.append(cw.get("w", ""))
                text = "".join(words).strip()
                if text:
                    print("🎧 识别结果:", text)

        def on_error(ws, err):
            print("❌ WebSocket 错误:", err)

        def on_close(ws, code, reason):
            self.connected = False
            print("🔌 WebSocket 关闭")
            self.stop_audio()

        self.ws = websocket.WebSocketApp(
            self.ws_url,
            header=headers,
            on_open=on_open,
            on_message=on_message,
            on_error=on_error,
            on_close=on_close
        )
        threading.Thread(target=self.ws.run_forever,
                         kwargs={"sslopt": {"cert_reqs": ssl.CERT_NONE}},
                         daemon=True).start()

    def _audio_loop(self):
        stream = self.audio.open(format=self.format,
                                 channels=self.channels,
                                 rate=self.rate,
                                 input=True,
                                 frames_per_buffer=self.chunk)
        print("🎤 开始采集麦克风音频...")
        try:
            while not self.stop_audio_flag.is_set() and self.connected:
                buf = stream.read(self.chunk, exception_on_overflow=False)
                frame = {
                    "common": {"app_id": self.appid},
                    "business": {"language": "zh_cn", "domain": "iat", "accent": "mandarin"},
                    "data": {
                        "status": 1,
                        "format": "audio/L16;rate=16000",
                        "encoding": "raw",
                        "audio": base64.b64encode(buf).decode('utf-8')
                    }
                }
                self.ws.send(json.dumps(frame))
                time.sleep(0.25)
            end_frame = {
                "data": {
                    "status": 2,
                    "format": "audio/L16;rate=16000",
                    "encoding": "raw",
                    "audio": ""
                }
            }
            self.ws.send(json.dumps(end_frame))
        finally:
            stream.stop_stream()
            stream.close()

    def stop_audio(self):
        self.stop_audio_flag.set()
        print("🛑 停止录音")

    def close(self):
        try:
            self.stop_audio()
            if self.ws:
                self.ws.close()
            if self.audio:
                self.audio.terminate()
        except Exception as e:
            print("关闭异常:", e)


# -----------------------------
# 测试入口
# -----------------------------
if __name__ == "__main__":
    # ⚠️ 请替换成你自己的 APPID / APIKey / APISecret
    APPID = "1ad13da5"
    APIKey = "M2RiMWY4MmJkNGM0MWU3NjUyNTI5YWJj"
    APISecret = "2a0b2680a6e982bbcc78444035675871"

    client = XFYunClient(APPID, APIKey, APISecret)
    client.connect()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        client.close()
