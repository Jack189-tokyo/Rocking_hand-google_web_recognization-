import os
import tkinter as tk
import random
import math
import re
import threading
import time
import pygame
import speech_recognition as sr


# -----------------------------
# 音乐播放器
# -----------------------------
class RockPlayer:
    def __init__(self):
        pygame.mixer.init()
        self.volume = 1.0
        pygame.mixer.music.set_volume(self.volume)

        base_path = os.path.dirname(os.path.abspath(__file__))
        songs_dir = os.path.join(os.path.dirname(base_path), "songs")
        self.playlist = {
            "nirvana": os.path.join(songs_dir, "nirvana_smells_like_teen_spirit.mp3"),
            "metallica": os.path.join(songs_dir, "metallica_enter_sandman.mp3"),
            "acdc": os.path.join(songs_dir, "acdc_back_in_black.mp3"),
            "tongyang": os.path.join(songs_dir, "miserable_faith_Life.flac"),
            "caodong": os.path.join(songs_dir, "No_party_for_caodong_mud.mp3"),
            "EscapePlan": os.path.join(songs_dir, "EscapePlan_Chemical_Bus.flac")
        }
        self.current_song = None
        self.song_order = list(self.playlist.keys())
        self.song_index = 0

    def play_song(self, band):
        if band in self.playlist:
            song = self.playlist[band]
            if not os.path.exists(song):
                print(f"❌ 文件不存在: {song}")
                return
            pygame.mixer.music.load(song)
            pygame.mixer.music.play()
            self.current_song = band
            print(f"正在播放 {band} 🎸")
        else:
            print("未找到该乐队的歌曲")

    def stop_song(self):
        pygame.mixer.music.stop()
        self.current_song = None
        print("音乐已停止 ✋")

    def next_song(self):
        self.song_index = (self.song_index + 1) % len(self.song_order)
        next_band = self.song_order[self.song_index]
        self.play_song(next_band)

    def set_volume(self, value: float):
        self.volume = max(0.0, min(1.0, value))
        pygame.mixer.music.set_volume(self.volume)
        print(f"音量已设置为 {int(self.volume * 100)}%")

    def volume_up(self, step=0.1):
        self.set_volume(self.volume + step)

    def volume_down(self, step=0.1):
        self.set_volume(self.volume - step)


# -----------------------------
# 命令控制
# -----------------------------
class VoiceControl:
    def __init__(self, player, ui):
        self.player = player
        self.ui = ui

    def execute_command(self, command: str):
        text = command.lower().strip()
        print("VoiceControl 接收到识别文本:", text)

        # 播放指定歌曲
        if ("nirvana" in text) or ("尼尔瓦纳" in text) or ("涅槃" in text):
            self.player.play_song("nirvana")
            self.ui.feedback("正在播放 Nirvana 🎸")
            return

        if ("metallica" in text) or ("金属乐队" in text) or ("金属lica" in text):
            self.player.play_song("metallica")
            self.ui.feedback("正在播放 Metallica 🤘")
            return

        if ("acdc" in text) or ("ac/dc" in text) or ("交流直流" in text):
            self.player.play_song("acdc")
            self.ui.feedback("正在播放 AC/DC ⚡")
            return

        if ("草东" in text) or ("草东没有派对" in text) or ("烂泥" in text):
            self.player.play_song("caodong")
            self.ui.feedback("正在播放 烂泥 ！")
            return

        if ("痛仰" in text) or ("痛仰乐队" in text) or ("改变你的生活" in text)or("痛痒" in text) or ("痛苦的信仰" in text):
            self.player.play_song("tongyang")
            self.ui.feedback("正在播放 改变你的生活*")
            return

        if ("逃跑" in text) or ("逃跑计划" in text) or ("chemical" in text)or("bus" in text) or ("chemical bus" in text):
            self.player.play_song("EscapePlan")
            self.ui.feedback("正在播放 Chemical Bus &")
            return

        # 音量控制（百分比或增减）
        if "音量" in text:
            match = re.search(r"音量.*?(\d+)", text)
            if match:
                value = int(match.group(1)) / 100.0
                self.player.set_volume(value)
                self.ui.feedback(f"音量已设置为 {match.group(1)}% 🔊")
                return
            if ("增加" in text) or ("调高" in text) or ("加大" in text):
                self.player.volume_up()
                self.ui.feedback("音量增加 🔊")
                return
            if ("减小" in text) or ("调低" in text) or ("降低" in text):
                self.player.volume_down()
                self.ui.feedback("音量减小 🔉")
                return

        # 其他控制
        if ("停止" in text) or ("stop" in text):
            self.player.stop_song()
            self.ui.feedback("音乐已停止 ✋")
            return

        if ("下一首" in text) or ("next" in text):
            self.player.next_song()
            self.ui.feedback("切换到下一首 🔄")
            return

        # 在 VoiceControl.execute_command 方法中：
        # 在 VoiceControl.execute_command 方法中：

        # 摇滚模式切换
        if ("摇滚模式" in text) or ("rock mode" in text) or ("摇滚模式" in text):
            is_rock = self.ui.toggle_rock_mode()
            if is_rock:
                self.ui.feedback("🔥 摇滚模式已开启！")
            else:
                self.ui.feedback("🎵 返回普通模式")
            return

        # 流行模式切换
        if ("流行模式" in text) or ("pop mode" in text) or ("流行" in text):
            is_pop = self.ui.toggle_pop_mode()
            if is_pop:
                self.ui.feedback("✨ 流行模式已开启！")
            else:
                self.ui.feedback("🎵 返回普通模式")
            return

        if ("灯光闪烁" in text):
            self.ui.feedback("💡 灯光闪烁效果！")
            return

        self.ui.feedback("未识别的命令 ❓")


# -----------------------------
# 本地语音识别
# -----------------------------
class LocalSpeechRecognizer:
    """使用 speech_recognition 库进行本地语音识别"""

    def __init__(self, on_text_callback):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.on_text_callback = on_text_callback
        self.is_listening = False
        self.stop_listening_flag = threading.Event()

        # 调整环境噪声阈值
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            print("✅ 环境噪声校准完成")

    def start_listening(self):
        """开始持续监听语音"""
        if self.is_listening:
            return

        self.is_listening = True
        self.stop_listening_flag.clear()
        threading.Thread(target=self._listen_loop, daemon=True).start()

    def _listen_loop(self):
        """持续监听循环"""
        while self.is_listening and not self.stop_listening_flag.is_set():
            try:
                with self.microphone as source:
                    print("🎤 正在聆听...")
                    audio = self.recognizer.listen(
                        source,
                        timeout=None,  # 无限等待
                        phrase_time_limit=3  # 每次录音最多3秒
                    )

                # 识别语音
                try:
                    text = self.recognizer.recognize_google(audio, language="zh-CN")
                    print(f"🎧 识别结果: {text}")

                    # 回调处理命令
                    if self.on_text_callback and text.strip():
                        self.on_text_callback(text)

                except sr.UnknownValueError:
                    print("❌ 无法识别语音")
                except sr.RequestError as e:
                    print(f"❌ 语音识别服务错误: {e}")

            except Exception as e:
                print(f"❌ 监听异常: {e}")
                time.sleep(0.5)

    def stop_listening(self):
        """停止监听"""
        self.is_listening = False
        self.stop_listening_flag.set()

    def listen_once(self, timeout=3):
        """单次语音识别"""
        try:
            with self.microphone as source:
                print("🎤 请说话...")
                audio = self.recognizer.listen(source, timeout=timeout)

            try:
                text = self.recognizer.recognize_google(audio, language="zh-CN")
                print(f"🎧 识别结果: {text}")
                return text
            except sr.UnknownValueError:
                print("❌ 无法识别语音")
                return None
            except sr.RequestError as e:
                print(f"❌ 语音识别服务错误: {e}")
                return None

        except sr.WaitTimeoutError:
            print("⏰ 等待超时")
            return None
        except Exception as e:
            print(f"❌ 识别异常: {e}")
            return None


# -----------------------------
# 星空 GUI
# -----------------------------
# -----------------------------
# 星空 GUI
# -----------------------------
# -----------------------------
# 星空 GUI
# -----------------------------
# -----------------------------
# 星空 GUI
# -----------------------------
# -----------------------------
# 星空 GUI
# -----------------------------
class RockUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Rocking Hand - 星空模式")
        self.root.configure(bg="black")
        self.rec_button = None
        self.rec_button_state = False
        self.rec_flash_speed = 500

        # 模式标志
        self.rock_mode = False
        self.pop_mode = False  # 新增：流行模式标志

        # 直接显示星空界面，无需登录
        self._init_ui()

        # 语音识别组件
        self.voice_control = None
        self.recognizer = None

    def _init_ui(self):
        """初始化用户界面"""
        # 主画布
        self.canvas = tk.Canvas(self.root, width=800, height=600, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # 欢迎文字
        welcome_text = self.canvas.create_text(
            400, 50,
            text="🎸 Rocking Hand 语音控制 🎸",
            fill="white",
            font=("Arial", 20, "bold"),
            tags="welcome_text"
        )

        # 提示文字
        hint_text = self.canvas.create_text(
            400, 100,
            text="点击星球开始语音识别，再次点击停止",
            fill="#888",
            font=("Arial", 12),
            tags="hint_text"
        )

        # 模式提示
        self.mode_label = self.canvas.create_text(
            400, 550,
            text="当前模式：普通模式",
            fill="#888",
            font=("Arial", 12),
            tags="mode_label"
        )

        # 星球按钮画布
        self.rec_button = tk.Canvas(self.root, width=200, height=200, bg="black", highlightthickness=0)
        self.rec_button.place(x=300, y=200)

        # 星球主体
        self.planet = self.rec_button.create_oval(60, 60, 140, 140, fill="white", outline="")

        # 环参数
        self.rings = []
        self.ring_colors = ["#80d0ff", "#60c0ff", "#40b0ff"]
        self.ring_angle = 0  # 初始角度

        for color in self.ring_colors:
            ring = self.rec_button.create_oval(40, 90, 160, 110, outline=color, width=2)
            self.rings.append(ring)

        # 火焰效果元素
        self.flames = []
        self.flame_count = 8
        self.flame_angle = 0
        for _ in range(self.flame_count):
            flame = self.rec_button.create_polygon([0, 0, 0, 0, 0, 0], fill="red", outline="orange", width=1)
            self.flames.append(flame)

        # 绑定鼠标事件
        self.rec_button.bind("<ButtonPress-1>", self.start_recording)
        self.rec_button.bind("<ButtonRelease-1>", self.stop_recording)

        # 反馈标签
        self.feedback_label = self.canvas.create_text(
            400, 570,
            text="点击星球开始语音控制",
            fill="white",
            font=("Arial", 16),
            tags="feedback_text"
        )

        # 星星呼吸动画参数
        self.star_breath_phase = 0
        self.star_breath_speed = 0.08

        # 陨石相关参数
        self.meteors = []  # 存储陨石对象
        self.max_meteors = 3  # 普通模式最大陨石数量
        self.meteor_spawn_timer = 0
        self.meteor_spawn_interval = random.randint(100, 300)  # 随机生成间隔

        # 陨石颜色定义
        self.meteor_colors_rock = {
            "body": "#E34234",  # 朱红色
            "core": "#FF6B6B",  # 亮红色核心
            "trail": "#FFA07A"  # 浅色拖尾
        }

        self.meteor_colors_pop = {
            "body": "#9B30FF",  # 紫色
            "core": "#BF5FFF",  # 亮紫色核心
            "trail": "#D1B2FF"  # 浅紫色拖尾
        }

        self.meteor_colors_normal = {
            "body": "#E34234",  # 朱红色
            "core": "#FF6B6B",  # 亮红色核心
            "trail": "#FFA07A"  # 浅色拖尾
        }

        # 启动动画
        self._animate_planet()
        self._animate_flames()
        self._animate_meteors()  # 陨石动画

        # 创建一些初始星星
        self.stars = []
        for _ in range(50):
            x = random.randint(0, 800)
            y = random.randint(0, 600)
            size = random.randint(1, 4)
            breath_phase = random.random() * math.pi * 2  # 随机初始相位
            star = self.canvas.create_oval(x, y, x + size, y + size, fill="white", outline="")
            self.stars.append((star, breath_phase, size, x, y))  # 保存星星的更多信息

        # 启动星星动画
        self._animate_stars()

    def _get_current_mode(self):
        """获取当前模式字符串"""
        if self.rock_mode:
            return "摇滚模式"
        elif self.pop_mode:
            return "流行模式"
        else:
            return "普通模式"

    def _update_mode_label(self):
        """更新模式标签"""
        if hasattr(self, 'mode_label'):
            mode_text = f"当前模式：{self._get_current_mode()}"
            if self.rock_mode:
                mode_color = "red"
            elif self.pop_mode:
                mode_color = "#4169E1"  # 皇家蓝
            else:
                mode_color = "#888"
            self.canvas.itemconfig(self.mode_label, text=mode_text, fill=mode_color)

    def _animate_planet(self):
        """星球动画"""
        if self.rec_button:
            # 根据当前模式决定颜色
            if self.rock_mode:
                # 摇滚模式：星球为红色，星环为黄色
                planet_color = "red"
                ring_color = "yellow"
                flash_color = "darkred"  # 闪烁时的颜色

                # 星球闪烁效果
                current_color = self.rec_button.itemcget(self.planet, "fill")
                if current_color == "red":
                    new_color = "#ff4444"  # 亮红色
                elif current_color == "#ff4444":
                    new_color = "red"
                else:
                    new_color = "red"

                self.rec_button.itemconfig(self.planet, fill=new_color)
            elif self.pop_mode:
                # 流行模式：星球为蓝色
                current_color = self.rec_button.itemcget(self.planet, "fill")
                if current_color == "blue":
                    new_color = "#4169E1"  # 皇家蓝
                elif current_color == "#4169E1":
                    new_color = "#4682B4"  # 钢蓝色
                elif current_color == "#4682B4":
                    new_color = "blue"
                else:
                    new_color = "blue"
                self.rec_button.itemconfig(self.planet, fill=new_color)
            else:
                # 普通模式
                planet_color = "white"
                ring_color = "#80d0ff"
                current_color = self.rec_button.itemcget(self.planet, "fill")
                new_color = "white" if current_color == "gray" else "gray"
                self.rec_button.itemconfig(self.planet, fill=new_color)

            # 环旋转：通过角度偏移调整椭圆坐标
            self.ring_angle += 5
            angle_rad = math.radians(self.ring_angle)
            cx, cy = 100, 100  # 星球中心
            rx, ry = 70, 20  # 椭圆半径

            for i, ring in enumerate(self.rings):
                dx = rx * math.cos(angle_rad + i * 0.2)
                dy = ry * math.sin(angle_rad + i * 0.2)
                self.rec_button.coords(ring, cx - dx, cy - dy, cx + dx, cy + dy)

                if self.rock_mode:
                    # 摇滚模式下星环为黄色
                    if i == 0:
                        ring_fill = "yellow"
                    elif i == 1:
                        ring_fill = "#ffff00"  # 亮黄
                    else:
                        ring_fill = "#ffcc00"  # 橙黄
                    self.rec_button.itemconfig(ring, outline=ring_fill)
                elif self.pop_mode:
                    # 流行模式下星环为紫色
                    if i == 0:
                        ring_fill = "#9370DB"  # 中紫色
                    elif i == 1:
                        ring_fill = "#9B30FF"  # 亮紫色
                    else:
                        ring_fill = "#8A2BE2"  # 蓝紫色
                    self.rec_button.itemconfig(ring, outline=ring_fill)
                else:
                    # 普通模式
                    self.rec_button.itemconfig(ring,
                                               outline=new_color if i % 2 == 0 else self.ring_colors[i])

            # 闪烁速度
            if self.rock_mode:
                speed = 100  # 摇滚模式下闪烁更快
            elif self.pop_mode:
                speed = 150  # 流行模式中等速度
            elif self.rec_button_state:
                speed = 200
            else:
                speed = 600

            self.root.after(speed, self._animate_planet)

    def _animate_flames(self):
        """火焰动画效果（摇滚模式专用）"""
        if not self.rec_button or not self.rock_mode:
            # 如果不是摇滚模式，清理火焰
            for flame in self.flames:
                self.rec_button.itemconfig(flame, state="hidden")
            self.root.after(100, self._animate_flames)
            return

        # 摇滚模式：显示火焰效果
        self.flame_angle += 0.2
        cx, cy = 100, 100  # 星球中心
        planet_radius = 40  # 星球半径

        for i, flame in enumerate(self.flames):
            # 火焰位置
            angle = (2 * math.pi * i / self.flame_count) + self.flame_angle
            flame_length = 20 + 5 * math.sin(self.flame_angle + i)
            flame_width = 8 + 3 * math.cos(self.flame_angle + i)

            # 火焰起始点（在星球边缘）
            start_x = cx + planet_radius * math.cos(angle)
            start_y = cy + planet_radius * math.sin(angle)

            # 火焰顶点
            tip_x = cx + (planet_radius + flame_length) * math.cos(angle)
            tip_y = cy + (planet_radius + flame_length) * math.sin(angle)

            # 火焰底部两个点
            left_x = cx + (planet_radius - flame_width / 2) * math.cos(angle - 0.3)
            left_y = cy + (planet_radius - flame_width / 2) * math.sin(angle - 0.3)

            right_x = cx + (planet_radius - flame_width / 2) * math.cos(angle + 0.3)
            right_y = cy + (planet_radius - flame_width / 2) * math.sin(angle + 0.3)

            # 更新火焰形状
            self.rec_button.coords(flame,
                                   tip_x, tip_y,
                                   left_x, left_y,
                                   right_x, right_y
                                   )

            # 火焰颜色变化
            if int(time.time() * 10) % 3 == 0:
                flame_color = "red"
            elif int(time.time() * 10) % 3 == 1:
                flame_color = "orange"
            else:
                flame_color = "#ff6600"  # 橙红色

            self.rec_button.itemconfig(flame, fill=flame_color, outline=flame_color)
            self.rec_button.itemconfig(flame, state="normal")

        self.root.after(50, self._animate_flames)

    def _get_current_meteor_colors(self):
        """获取当前模式的陨石颜色"""
        if self.rock_mode:
            return self.meteor_colors_rock
        elif self.pop_mode:
            return self.meteor_colors_pop
        else:
            return self.meteor_colors_normal

    def _get_current_max_meteors(self):
        """获取当前模式的最大陨石数量"""
        if self.pop_mode:
            return 6  # 流行模式下更多陨石
        else:
            return 3  # 普通模式和摇滚模式

    def _create_meteor(self):
        """创建一个新的陨石"""
        current_max_meteors = self._get_current_max_meteors()
        if len(self.meteors) >= current_max_meteors:
            return

        # 随机生成陨石参数
        start_x = random.randint(650, 800)  # 从右上角开始
        start_y = random.randint(0, 100)  # 随机起始高度
        size = random.randint(4, 8)  # 陨石大小

        # 随机速度
        speed_x = random.uniform(-5, -3)  # 向左移动
        speed_y = random.uniform(2, 4)  # 向下移动

        # 流行模式下速度稍慢
        if self.pop_mode:
            speed_x = speed_x * 0.7
            speed_y = speed_y * 0.7

        # 获取当前模式的陨石颜色
        meteor_colors = self._get_current_meteor_colors()

        # 创建陨石主体（椭圆）
        meteor_body = self.canvas.create_oval(
            start_x, start_y,
            start_x + size, start_y + size,
            fill=meteor_colors["body"],
            outline=meteor_colors["core"],
            width=1
        )

        # 创建陨石核心（更小的亮色核心）
        core_size = size * 0.5
        core_x = start_x + (size - core_size) / 2
        core_y = start_y + (size - core_size) / 2
        meteor_core = self.canvas.create_oval(
            core_x, core_y,
            core_x + core_size, core_y + core_size,
            fill=meteor_colors["core"],
            outline=""
        )

        # 存储拖尾粒子
        trail_particles = []

        # 添加初始拖尾粒子
        for _ in range(3):
            trail_x = start_x + random.randint(5, 15)
            trail_y = start_y + random.randint(-5, 5)
            trail_size = random.randint(1, 3)
            particle = self.canvas.create_oval(
                trail_x, trail_y,
                trail_x + trail_size, trail_y + trail_size,
                fill=meteor_colors["trail"],
                outline=""
            )
            trail_particles.append({
                "id": particle,
                "x": trail_x,
                "y": trail_y,
                "size": trail_size,
                "life": 1.0,  # 粒子寿命
                "life_decay": random.uniform(0.05, 0.1)  # 寿命衰减速度
            })

        # 存储陨石信息
        meteor_info = {
            "body_id": meteor_body,
            "core_id": meteor_core,
            "x": start_x,
            "y": start_y,
            "size": size,
            "speed_x": speed_x,
            "speed_y": speed_y,
            "trail_particles": trail_particles,
            "life": 1.0  # 陨石寿命（用于淡出效果）
        }

        self.meteors.append(meteor_info)

    def _update_meteor(self, meteor_info):
        """更新陨石位置和状态"""
        # 更新位置
        meteor_info["x"] += meteor_info["speed_x"]
        meteor_info["y"] += meteor_info["speed_y"]

        # 获取当前模式的陨石颜色
        meteor_colors = self._get_current_meteor_colors()

        # 更新陨石主体位置
        self.canvas.coords(
            meteor_info["body_id"],
            meteor_info["x"], meteor_info["y"],
            meteor_info["x"] + meteor_info["size"],
            meteor_info["y"] + meteor_info["size"]
        )

        # 更新陨石核心位置
        core_size = meteor_info["size"] * 0.5
        core_x = meteor_info["x"] + (meteor_info["size"] - core_size) / 2
        core_y = meteor_info["y"] + (meteor_info["size"] - core_size) / 2
        self.canvas.coords(
            meteor_info["core_id"],
            core_x, core_y,
            core_x + core_size,
            core_y + core_size
        )

        # 更新陨石颜色
        self.canvas.itemconfig(meteor_info["body_id"],
                               fill=meteor_colors["body"],
                               outline=meteor_colors["core"])
        self.canvas.itemconfig(meteor_info["core_id"],
                               fill=meteor_colors["core"])

        # 添加新的拖尾粒子
        if random.random() < 0.6:  # 60%概率添加新粒子
            trail_x = meteor_info["x"] + random.randint(5, 15)
            trail_y = meteor_info["y"] + random.randint(-5, 5)
            trail_size = random.randint(1, 3)
            particle = self.canvas.create_oval(
                trail_x, trail_y,
                trail_x + trail_size, trail_y + trail_size,
                fill=meteor_colors["trail"],
                outline=""
            )
            meteor_info["trail_particles"].append({
                "id": particle,
                "x": trail_x,
                "y": trail_y,
                "size": trail_size,
                "life": 1.0,
                "life_decay": random.uniform(0.05, 0.1)
            })

        # 更新拖尾粒子
        particles_to_remove = []
        for particle in meteor_info["trail_particles"]:
            # 减少粒子寿命
            particle["life"] -= particle["life_decay"]

            if particle["life"] <= 0:
                # 粒子死亡，标记移除
                self.canvas.delete(particle["id"])
                particles_to_remove.append(particle)
            else:
                # 更新粒子颜色（根据寿命淡出）
                alpha = particle["life"]
                r = int(int(meteor_colors["trail"][1:3], 16) * alpha)
                g = int(int(meteor_colors["trail"][3:5], 16) * alpha)
                b = int(int(meteor_colors["trail"][5:7], 16) * alpha)
                color = f"#{r:02x}{g:02x}{b:02x}"
                self.canvas.itemconfig(particle["id"], fill=color)

                # 粒子向后移动
                particle["x"] -= meteor_info["speed_x"] * 0.3
                particle["y"] -= meteor_info["speed_y"] * 0.3
                self.canvas.coords(
                    particle["id"],
                    particle["x"], particle["y"],
                    particle["x"] + particle["size"],
                    particle["y"] + particle["size"]
                )

        # 移除死亡的粒子
        for particle in particles_to_remove:
            meteor_info["trail_particles"].remove(particle)

        # 检查陨石是否移出屏幕
        if (meteor_info["x"] < -50 or meteor_info["x"] > 850 or
                meteor_info["y"] < -50 or meteor_info["y"] > 650):
            return False  # 需要移除

        return True  # 继续存在

    def _animate_meteors(self):
        """陨石动画"""
        # 随机生成新陨石
        self.meteor_spawn_timer += 1
        current_max_meteors = self._get_current_max_meteors()

        # 流行模式下生成速度更快
        spawn_interval = self.meteor_spawn_interval
        if self.pop_mode:
            spawn_interval = int(spawn_interval * 0.6)  # 流行模式下生成快40%

        if (self.meteor_spawn_timer >= spawn_interval and
                len(self.meteors) < current_max_meteors):
            self._create_meteor()
            self.meteor_spawn_timer = 0
            self.meteor_spawn_interval = random.randint(100, 300)

        # 更新所有陨石
        meteors_to_remove = []
        for meteor in self.meteors:
            if not self._update_meteor(meteor):
                # 陨石移出屏幕，标记移除
                meteors_to_remove.append(meteor)

        # 移除已移出屏幕的陨石
        for meteor in meteors_to_remove:
            # 删除陨石主体和核心
            self.canvas.delete(meteor["body_id"])
            self.canvas.delete(meteor["core_id"])

            # 删除所有拖尾粒子
            for particle in meteor["trail_particles"]:
                self.canvas.delete(particle["id"])

            self.meteors.remove(meteor)

        # 继续动画
        self.root.after(30, self._animate_meteors)  # 约33帧/秒

    def _animate_stars(self):
        """星星动画"""
        if not self.canvas:
            return

        # 更新呼吸相位
        self.star_breath_phase += self.star_breath_speed
        if self.star_breath_phase > 2 * math.pi:
            self.star_breath_phase -= 2 * math.pi

        for i, (star, breath_phase, size, x, y) in enumerate(self.stars):
            if self.rock_mode:
                # 摇滚模式：黄色星星 + 呼吸效果
                breath_intensity = 0.3 + 0.7 * (math.sin(breath_phase + self.star_breath_phase) + 1) / 2
                base_brightness = 128
                brightness = int(base_brightness * breath_intensity)
                brightness = max(50, min(255, brightness))

                hue_variation = math.sin(breath_phase) * 0.3
                if hue_variation < -0.1:
                    r = brightness
                    g = int(brightness * 0.8)
                    b = 0
                elif hue_variation > 0.1:
                    r = brightness
                    g = brightness
                    b = int(brightness * 0.3)
                else:
                    r = brightness
                    g = brightness
                    b = 0

                star_color = f"#{r:02x}{g:02x}{b:02x}"

                breath_size = size + 0.5 * math.sin(breath_phase + self.star_breath_phase)
                breath_size = max(1, min(6, breath_size))

                new_x = x + random.randint(-1, 1)
                new_y = y + random.randint(-1, 1)
                new_x = max(0, min(800, new_x))
                new_y = max(0, min(600, new_y))

                self.canvas.coords(star,
                                   new_x, new_y,
                                   new_x + breath_size,
                                   new_y + breath_size
                                   )

                self.canvas.itemconfig(star, fill=star_color)

                new_breath_phase = breath_phase + 0.05 + random.random() * 0.02
                if new_breath_phase > 2 * math.pi:
                    new_breath_phase -= 2 * math.pi

                self.stars[i] = (star, new_breath_phase, size, new_x, new_y)

            elif self.pop_mode:
                # 流行模式：蓝色星星 + 呼吸效果
                breath_intensity = 0.4 + 0.6 * (math.sin(breath_phase + self.star_breath_phase) + 1) / 2
                base_brightness = 150
                brightness = int(base_brightness * breath_intensity)
                brightness = max(60, min(255, brightness))

                # 蓝色色调变化
                hue_variation = math.sin(breath_phase) * 0.4
                if hue_variation < -0.2:
                    # 深蓝色
                    r = 0
                    g = int(brightness * 0.5)
                    b = brightness
                elif hue_variation > 0.2:
                    # 天蓝色
                    r = int(brightness * 0.3)
                    g = int(brightness * 0.7)
                    b = brightness
                else:
                    # 纯蓝色
                    r = 0
                    g = int(brightness * 0.6)
                    b = brightness

                star_color = f"#{r:02x}{g:02x}{b:02x}"

                # 流行模式下星星闪烁更柔和
                breath_size = size + 0.3 * math.sin(breath_phase + self.star_breath_phase)
                breath_size = max(1, min(5, breath_size))

                # 更平滑的移动
                new_x = x + random.random() - 0.5
                new_y = y + random.random() - 0.5
                new_x = max(0, min(800, new_x))
                new_y = max(0, min(600, new_y))

                self.canvas.coords(star,
                                   new_x, new_y,
                                   new_x + breath_size,
                                   new_y + breath_size
                                   )

                self.canvas.itemconfig(star, fill=star_color)

                new_breath_phase = breath_phase + 0.04 + random.random() * 0.01
                if new_breath_phase > 2 * math.pi:
                    new_breath_phase -= 2 * math.pi

                self.stars[i] = (star, new_breath_phase, size, new_x, new_y)

            else:
                # 普通模式：白色星星
                brightness = int((math.sin(breath_phase) + 1) * 127 + 128)
                color = f"#{brightness:02x}{brightness:02x}{brightness:02x}"

                normal_size = size + 0.2 * math.sin(breath_phase)
                normal_size = max(1, min(4, normal_size))

                self.canvas.coords(star,
                                   x, y,
                                   x + normal_size,
                                   y + normal_size
                                   )
                self.canvas.itemconfig(star, fill=color)

                new_breath_phase = breath_phase + 0.05
                if new_breath_phase > 2 * math.pi:
                    new_breath_phase -= 2 * math.pi

                self.stars[i] = (star, new_breath_phase, size, x, y)

        # 不同模式下的动画速度
        if self.rock_mode:
            delay = 50
        elif self.pop_mode:
            delay = 60
        else:
            delay = 80

        self.root.after(delay, self._animate_stars)

    def start_recording(self, event=None):
        """开始录音"""
        if self.rec_button_state:  # 如果已经在录音，则不重复开始
            return

        self.rec_button_state = True
        self.feedback("🎤 开始语音识别...")

        # 添加一些星星效果
        for _ in range(20):
            x = random.randint(0, 800)
            y = random.randint(0, 600)
            size = random.randint(2, 4)

            if self.rock_mode:
                star_color = "#ffff00"  # 摇滚模式用亮黄色
            elif self.pop_mode:
                star_color = "#4169E1"  # 流行模式用蓝色
            else:
                star_color = "white"  # 普通模式用白色

            star = self.canvas.create_oval(x, y, x + size, y + size, fill=star_color, outline="")
            breath_phase = random.random() * math.pi * 2
            self.stars.append((star, breath_phase, size, x, y))

        # 开始语音识别
        if self.recognizer:
            self.recognizer.start_listening()

    def stop_recording(self, event=None):
        """停止录音"""
        self.rec_button_state = False
        self.feedback("🛑 停止语音识别")

        # 停止语音识别
        if self.recognizer:
            self.recognizer.stop_listening()

        # 生成更多星星
        for _ in range(30):
            x = random.randint(0, 800)
            y = random.randint(0, 600)
            size = random.randint(1, 5)

            if self.rock_mode:
                star_color = "#ffff00"  # 摇滚模式用亮黄色
            elif self.pop_mode:
                star_color = "#4169E1"  # 流行模式用蓝色
            else:
                star_color = "white"  # 普通模式用白色

            star = self.canvas.create_oval(x, y, x + size, y + size, fill=star_color, outline="")
            breath_phase = random.random() * math.pi * 2
            self.stars.append((star, breath_phase, size, x, y))

    def feedback(self, text: str):
        """显示反馈信息"""
        if self.canvas and self.feedback_label:
            if self.rock_mode:
                # 摇滚模式：红色字体
                self.canvas.itemconfig(self.feedback_label, text=text, fill="red")
                self.canvas.itemconfig("welcome_text", fill="red")
                self.canvas.itemconfig("hint_text", fill="#ff6666")
            elif self.pop_mode:
                # 流行模式：蓝色字体
                self.canvas.itemconfig(self.feedback_label, text=text, fill="#4169E1")
                self.canvas.itemconfig("welcome_text", fill="#4169E1")
                self.canvas.itemconfig("hint_text", fill="#6495ED")
            else:
                # 普通模式
                self.canvas.itemconfig(self.feedback_label, text=text, fill="white")
                self.canvas.itemconfig("welcome_text", fill="white")
                self.canvas.itemconfig("hint_text", fill="#888")

        # 更新模式标签
        self._update_mode_label()

    def toggle_rock_mode(self):
        """切换摇滚模式"""
        if self.rock_mode:
            # 如果已经是摇滚模式，关闭它
            self.rock_mode = False
            self.feedback("🎵 返回普通模式")
            self._update_normal_mode_colors()
            self.star_breath_speed = 0.08
        else:
            # 开启摇滚模式，关闭其他模式
            self.rock_mode = True
            self.pop_mode = False
            self.feedback("🔥 摇滚模式已开启！")
            self._update_rock_mode_colors()
            self.star_breath_speed = 0.12

        self._update_mode_label()
        return self.rock_mode

    def toggle_pop_mode(self):
        """切换流行模式"""
        if self.pop_mode:
            # 如果已经是流行模式，关闭它
            self.pop_mode = False
            self.feedback("🎵 返回普通模式")
            self._update_normal_mode_colors()
            self.star_breath_speed = 0.08
        else:
            # 开启流行模式，关闭其他模式
            self.pop_mode = True
            self.rock_mode = False
            self.feedback("✨ 流行模式已开启！")
            self._update_pop_mode_colors()
            self.star_breath_speed = 0.10

        self._update_mode_label()
        return self.pop_mode

    def _update_rock_mode_colors(self):
        """更新为摇滚模式颜色"""
        if self.rec_button:
            # 星球变为红色
            self.rec_button.itemconfig(self.planet, fill="red")

            # 星环变为黄色
            for ring in self.rings:
                self.rec_button.itemconfig(ring, outline="yellow")

            # 显示火焰
            for flame in self.flames:
                self.rec_button.itemconfig(flame, state="normal")

        # 更新文本颜色
        if self.canvas:
            self.canvas.itemconfig("welcome_text", fill="red")
            self.canvas.itemconfig("hint_text", fill="#ff6666")
            self.canvas.itemconfig("feedback_text", fill="red")

        # 立即将所有星星变为黄色
        for i, (star, breath_phase, size, x, y) in enumerate(self.stars):
            self.canvas.itemconfig(star, fill="#ffff00")

    def _update_pop_mode_colors(self):
        """更新为流行模式颜色"""
        if self.rec_button:
            # 星球变为蓝色
            self.rec_button.itemconfig(self.planet, fill="blue")

            # 星环变为紫色
            for i, ring in enumerate(self.rings):
                if i == 0:
                    ring_color = "#9370DB"  # 中紫色
                elif i == 1:
                    ring_color = "#9B30FF"  # 亮紫色
                else:
                    ring_color = "#8A2BE2"  # 蓝紫色
                self.rec_button.itemconfig(ring, outline=ring_color)

            # 隐藏火焰
            for flame in self.flames:
                self.rec_button.itemconfig(flame, state="hidden")

        # 更新文本颜色
        if self.canvas:
            self.canvas.itemconfig("welcome_text", fill="#4169E1")
            self.canvas.itemconfig("hint_text", fill="#6495ED")
            self.canvas.itemconfig("feedback_text", fill="#4169E1")

        # 立即将所有星星变为蓝色
        for i, (star, breath_phase, size, x, y) in enumerate(self.stars):
            self.canvas.itemconfig(star, fill="#4169E1")

    def _update_normal_mode_colors(self):
        """更新为普通模式颜色"""
        if self.rec_button:
            # 星球恢复闪烁
            current_color = self.rec_button.itemcget(self.planet, "fill")
            new_color = "white" if current_color == "gray" else "gray"
            self.rec_button.itemconfig(self.planet, fill=new_color)

            # 星环恢复原始颜色
            for i, ring in enumerate(self.rings):
                self.rec_button.itemconfig(ring, outline=self.ring_colors[i])

            # 隐藏火焰
            for flame in self.flames:
                self.rec_button.itemconfig(flame, state="hidden")

        # 恢复文本颜色
        if self.canvas:
            self.canvas.itemconfig("welcome_text", fill="white")
            self.canvas.itemconfig("hint_text", fill="#888")
            self.canvas.itemconfig("feedback_text", fill="white")

    def run(self):
        """运行主程序"""
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # 居中显示窗口
        window_width = 800
        window_height = 600
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        self.root.mainloop()

    def _on_close(self):
        """关闭窗口时的清理工作"""
        if self.recognizer:
            self.recognizer.stop_listening()
        self.root.destroy()


# -----------------------------
# 程序装配
# -----------------------------
def main():
    # 创建播放器
    player = RockPlayer()

    # 创建UI
    ui = RockUI()

    # 创建语音控制
    voice_control = VoiceControl(player, ui)
    ui.voice_control = voice_control

    # 创建语音识别器
    try:
        recognizer = LocalSpeechRecognizer(voice_control.execute_command)
        ui.recognizer = recognizer
        print("✅ 语音识别器初始化成功")
    except Exception as e:
        print(f"❌ 语音识别器初始化失败: {e}")
        print("请检查是否安装了麦克风")
        ui.feedback("语音识别初始化失败，请检查麦克风")

    # 运行主界面
    ui.run()


if __name__ == "__main__":
    main()