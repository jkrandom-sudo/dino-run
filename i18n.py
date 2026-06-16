"""Bilingual strings."""
from __future__ import annotations

STRINGS = {
    "en": {
        "title": "DINO-RUN",
        "menu_play": "[P] Play",
        "menu_settings": "[S] Settings",
        "menu_scores": "[L] Leaderboard",
        "menu_help": "[H] Help",
        "menu_quit": "[Q] Quit",
        "prompt_choice": "Choose: ",
        "press_jump": "Press SPACE / UP / W to jump.  P=pause  Q=quit",
        "score_label": "Score: {score}",
        "high_label": "High: {high}",
        "speed_label": "Speed: {speed}",
        "press_enter": "Press Enter to continue...",
        "paused": "-- PAUSED --   Enter to resume, Q+Enter to quit",
        "game_over": "GAME OVER  —  score {score}",
        "new_high": "NEW HIGH SCORE!",
        "play_again": "Play again? (y/n): ",
        "enter_name": "Enter name (or blank for 'Player'): ",
        "settings_title": "Settings",
        "set_lang": "[1] Language: {value}",
        "set_sound": "[2] Sound: {value}",
        "set_volume": "[3] Volume: {value}",
        "set_speed": "[4] Initial speed: {value}",
        "set_back": "[B] Back",
        "on": "ON",
        "off": "OFF",
        "speed_slow": "slow",
        "speed_normal": "normal",
        "speed_fast": "fast",
        "scores_title": "Leaderboard (Top 10)",
        "scores_empty": "(no scores yet)",
        "scores_header": "Rank   Name              Score    Date",
        "help_title": "Help",
        "help_body": (
            "Run the dino across the desert. Jump cactuses and birds.\n"
            "Controls:\n"
            "  SPACE / UP / W  — jump\n"
            "  P                — pause\n"
            "  Q                — quit\n"
            "Score grows each tick. Speed increases every 200 points.\n"
            "If your terminal is too small (need ~60x14), the game auto-shrinks.\n"
        ),
        "goodbye": "Bye!",
        "lang_name": "English",
        "no_curses": "Real-time mode requires a terminal that supports curses.",
        "unknown_input": "Unknown input.",
    },
    "zh": {
        "title": "恐龙跑酷 / Dino-Run",
        "menu_play": "[P] 开始游戏",
        "menu_settings": "[S] 设置",
        "menu_scores": "[L] 排行榜",
        "menu_help": "[H] 帮助",
        "menu_quit": "[Q] 退出",
        "prompt_choice": "请选择: ",
        "press_jump": "空格 / ↑ / W 跳跃  P 暂停  Q 退出",
        "score_label": "得分: {score}",
        "high_label": "最高: {high}",
        "speed_label": "速度: {speed}",
        "press_enter": "按回车继续...",
        "paused": "-- 暂停 --   回车继续,Q + 回车退出",
        "game_over": "游戏结束 — 得分 {score}",
        "new_high": "刷新最高分!",
        "play_again": "再来一局?(y/n): ",
        "enter_name": "请输入玩家名(空白=玩家): ",
        "settings_title": "设置",
        "set_lang": "[1] 语言: {value}",
        "set_sound": "[2] 音效: {value}",
        "set_volume": "[3] 音量: {value}",
        "set_speed": "[4] 起始速度: {value}",
        "set_back": "[B] 返回",
        "on": "开",
        "off": "关",
        "speed_slow": "慢速",
        "speed_normal": "正常",
        "speed_fast": "快速",
        "scores_title": "排行榜 (Top 10)",
        "scores_empty": "(暂无记录)",
        "scores_header": "名次   玩家              分数     日期",
        "help_title": "帮助",
        "help_body": (
            "操作恐龙在沙漠中奔跑,跳过仙人掌和飞鸟。\n"
            "操作方式:\n"
            "  空格 / ↑ / W  跳跃\n"
            "  P              暂停\n"
            "  Q              退出\n"
            "每帧加分。每 200 分加速一档。\n"
            "终端窗口过小时(建议 ~60x14)将自动适配。\n"
        ),
        "goodbye": "再见!",
        "lang_name": "中文",
        "no_curses": "实时模式需要终端支持 curses。",
        "unknown_input": "无效输入。",
    },
}


class I18N:
    def __init__(self, lang: str = "zh") -> None:
        self.lang = lang if lang in STRINGS else "en"

    def set(self, lang: str) -> None:
        if lang in STRINGS:
            self.lang = lang

    def t(self, key: str, **kwargs) -> str:
        text = STRINGS[self.lang].get(key) or STRINGS["en"].get(key, key)
        if kwargs:
            return text.format(**kwargs)
        return text
