import speech_recognition as sr

def test_voice():
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        print("🎤 语音测试启动，请说话...")
        while True:
            try:
                # 监听语音
                audio = recognizer.listen(source)
                # 识别中文
                command = recognizer.recognize_google(audio, language="zh-CN")
                print("识别结果:", command)
            except sr.UnknownValueError:
                print("❌ 没听清楚，请再说一次")
            except sr.RequestError as e:
                print("⚠️ 语音识别服务错误:", e)

if __name__ == "__main__":
    test_voice()
