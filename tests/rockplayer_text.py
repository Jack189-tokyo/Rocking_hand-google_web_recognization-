# rockplayer_text.py
# 用于测试 RockPlayer 系统，不依赖麦克风

from rockplayer_core import RockPlayer, RockUI, VoiceControl

def run_test():
    # 初始化核心模块
    player = RockPlayer()
    ui = RockUI()
    vc = VoiceControl(player, ui)

    # 模拟输入命令
    test_commands = [
        "播放 Nirvana",
        "下一首",
        "播放 Metallica",
        "停止",
        "摇滚模式",
        "灯光闪烁"
    ]

    for cmd in test_commands:
        print(f"\n>>> 模拟输入: {cmd}")
        vc.execute_command(cmd)

if __name__ == "__main__":
    run_test()
