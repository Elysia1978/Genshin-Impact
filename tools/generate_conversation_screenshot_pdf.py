from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "submission" / "conversation_screenshot_pages_v2"
PDF_OUT = ROOT / "submission" / "conversation_summary_screenshot.pdf"


def find_chinese_font() -> Path:
    candidates = [
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf"),
        Path(r"C:\Windows\Fonts\simsun.ttc"),
    ]
    for font in candidates:
        if font.exists():
            return font
    raise FileNotFoundError("No Chinese font found in C:\\Windows\\Fonts")


def text_width(text: str, font: ImageFont.FreeTypeFont) -> int:
    box = font.getbbox(text)
    return box[2] - box[0]


def wrap_cjk(text: str, font: ImageFont.FreeTypeFont, width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        if not paragraph:
            lines.append("")
            continue

        current = ""
        for char in paragraph:
            trial = current + char
            if text_width(trial, font) <= width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = char
        if current:
            lines.append(current)
    return lines


def draw_pages() -> list[Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old_page in OUT_DIR.glob("page_*.png"):
        old_page.unlink()

    font_path = find_chinese_font()
    width, height = 1240, 1754
    margin_x, margin_y = 90, 85
    max_text_width = width - 2 * margin_x

    title_font = ImageFont.truetype(str(font_path), 42)
    h1_font = ImageFont.truetype(str(font_path), 30)
    body_font = ImageFont.truetype(str(font_path), 24)
    small_font = ImageFont.truetype(str(font_path), 21)
    mono_font = ImageFont.truetype(str(font_path), 21)

    font_map = {
        "title": title_font,
        "h1": h1_font,
        "body": body_font,
        "mono": mono_font,
    }
    line_height = {
        "title": 58,
        "h1": 42,
        "body": 36,
        "mono": 32,
    }

    content = [
        ("title", "此次会话整理：原神元素战斗模拟作业项目"),
        ("body", "整理日期：2026-07-26"),
        ("body", "本文件整理了本次对话中从项目参考、作业要求分析、玩法规则设计、UML 草案、Python 代码生成到最终打包的全过程。"),
        ("h1", "一、需求与作业要求"),
        ("body", "用户最初希望参考 babalae/better-genshin-impact 项目的一小部分，判断是否能用于完成小学期大作业。根据作业 PDF，项目需要进行面向对象架构设计，包含不少于 4 个类，类之间要有继承关系，建议使用工厂模式或其他设计范式；Python 代码应放在 src 文件夹下，根目录保留 main.py；说明文档与 AI 辅助记录放在 doc 文件夹下。"),
        ("h1", "二、选题变化"),
        ("body", "1. 参考开源项目：最初考虑从 Better Genshin Impact 中截取一小部分。整理后确定不直接迁移 C# 源码，只参考其系统拆分和任务调度思路。"),
        ("body", "2. 初始方案：曾考虑自动拾取等功能。由于作业要求 Python 面向对象设计，最终转向更容易表达类关系的战斗模拟系统。"),
        ("body", "3. 最终选题：确定为“基于回合制的原神元素反应战斗模拟系统”。"),
        ("h1", "三、核心架构演进"),
        ("body", "1. 用户提出父类 Combat_unit，包含 name、max_hp、hp、normal_attack。整理后将 normal_attack 设计为方法，并补充 base_attack、element、element_aura、defense、shield 等属性。"),
        ("body", "2. 用户提出 PlayableCharacter 子类，包含 element、energy、elemental_burst。整理后将 element 提升到父类，角色类保留 energy、max_energy、element_skill、element_burst。"),
        ("body", "3. 用户确认元素反应要单独成类。新增 ReactionSystem，负责反应判断、伤害倍率、附着变化和状态效果。"),
        ("body", "4. 讨论 1v1 下元素附着是否有意义。最终改为一个 Team 对一个 Enemy，Team 中两个角色，一个出战、一个待命。"),
        ("body", "5. 用户希望行动参照七圣召唤。最终规则为每回合只能执行普攻、元素战技、元素爆发、切换角色之一。"),
        ("body", "6. 用户补充敌人也会行动，但只有 normal_attack。Enemy 继承 CombatUnit，血量较多，玩家行动后敌人普通攻击当前出战角色。"),
        ("body", "7. 用户要求普攻获取能量大于元素战技。最终规则为普通攻击获得 2 点能量，元素战技获得 1 点能量。"),
        ("body", "8. 用户要求去除草元素和风元素及相关反应。Element 枚举仅保留 Pyro、Hydro、Electro、Cryo、Geo。"),
        ("h1", "四、最终类设计"),
        ("body", "CombatUnit：所有战斗单位的抽象父类。主要属性包括 name、max_hp、hp、base_attack、element、element_aura、defense、shield；主要方法包括 take_damage()、apply_element()、is_alive()。"),
        ("body", "PlayableCharacter：玩家角色，血量较低但技能更丰富。主要属性包括 energy、max_energy；主要方法包括 normal_attack()、element_skill()、element_burst()、gain_energy()、can_use_burst()。"),
        ("body", "Enemy：敌人，血量较高，行动方式简单。主要属性包括 frozen；主要方法包括 normal_attack()、set_frozen()。"),
        ("body", "Team：管理两个角色和当前出战角色。主要属性包括 characters、active_index；主要方法包括 get_active_character()、get_standby_character()、switch_character()、is_alive()。"),
        ("body", "ReactionSystem：独立处理元素反应。主要方法包括 trigger_reaction()、calculate_damage()、calculate_new_aura()、apply_reaction_effect()。"),
        ("body", "BattleSystem：控制回合流程。主要属性包括 player_team、enemy、reaction_system、turn_count；主要方法包括 execute_player_action()、execute_enemy_action()、run_turn()、winner()。"),
        ("h1", "五、UML 关系说明"),
        ("body", "CombatUnit 是抽象父类，PlayableCharacter 和 Enemy 继承它；Team 组合两个 PlayableCharacter；BattleSystem 依赖 Team、Enemy 和 ReactionSystem；PlayableCharacter 的元素战技与元素爆发调用 ReactionSystem 结算反应。"),
        ("mono", "classDiagram\nCombatUnit <|-- PlayableCharacter\nCombatUnit <|-- Enemy\nTeam \"1\" o-- \"2\" PlayableCharacter\nBattleSystem --> Team\nBattleSystem --> Enemy\nBattleSystem --> ReactionSystem\nPlayableCharacter ..> ReactionSystem"),
        ("h1", "六、元素反应设计"),
        ("body", "火 + 水：蒸发，根据先后顺序产生 1.5 或 2.0 倍伤害。"),
        ("body", "火 + 冰：融化，根据先后顺序产生 1.5 或 2.0 倍伤害。"),
        ("body", "火 + 雷：超载，在基础伤害上增加固定额外伤害。"),
        ("body", "水 + 雷：感电，在基础伤害上增加固定额外伤害。"),
        ("body", "水 + 冰：冻结，敌人进入 frozen 状态，下一次行动跳过。"),
        ("body", "冰 + 雷：超导，造成额外伤害，并让敌人防御下降 2 回合。"),
        ("body", "岩 + 火/水/雷/冰：结晶，为当前出战角色生成护盾。"),
        ("h1", "七、生成结果"),
        ("body", "本次会话最终生成了 Python 项目代码，并按照作业要求打包。提交包位于 submission/学号+姓名.zip，内部包含 main.py、src/ 源码目录、doc/说明文档.pdf 和 doc/AI辅助记录.pdf。运行 python main.py 可以看到完整的回合制战斗演示。"),
    ]

    pages: list[Path] = []
    page_number = 1
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    y = margin_y

    def flush_page() -> None:
        nonlocal image, draw, y, page_number
        draw.text(
            (width // 2, height - 48),
            f"- {page_number} -",
            fill=(120, 120, 120),
            font=small_font,
            anchor="mm",
        )
        page_path = OUT_DIR / f"page_{page_number}.png"
        image.save(page_path)
        pages.append(page_path)
        page_number += 1
        image = Image.new("RGB", (width, height), "white")
        draw = ImageDraw.Draw(image)
        y = margin_y

    for kind, text in content:
        font = font_map[kind]
        if kind == "title":
            if y + 80 > height - margin_y:
                flush_page()
            draw.text((width // 2, y), text, fill=(25, 40, 62), font=font, anchor="ma")
            y += 74
            continue

        lines = wrap_cjk(text, font, max_text_width)
        paragraph_gap = 18 if kind != "h1" else 10
        needed_height = len(lines) * line_height[kind] + paragraph_gap
        if y + needed_height > height - margin_y:
            flush_page()

        if kind == "h1":
            draw.rectangle(
                (margin_x - 12, y - 6, width - margin_x + 12, y + 42),
                fill=(235, 240, 248),
            )
            color = (22, 50, 86)
        elif kind == "mono":
            draw.rectangle(
                (
                    margin_x - 10,
                    y - 8,
                    width - margin_x + 10,
                    y + len(lines) * line_height[kind] + 6,
                ),
                fill=(245, 247, 250),
                outline=(200, 208, 220),
            )
            color = (45, 55, 72)
        else:
            color = (30, 30, 30)

        for line in lines:
            draw.text((margin_x, y), line, fill=color, font=font)
            y += line_height[kind]
        y += paragraph_gap

    flush_page()
    return pages


def images_to_pdf(pages: list[Path]) -> None:
    page_width, page_height = A4
    c = canvas.Canvas(str(PDF_OUT), pagesize=A4)
    for page in pages:
        c.drawImage(
            ImageReader(str(page)),
            0,
            0,
            width=page_width,
            height=page_height,
            preserveAspectRatio=False,
            mask="auto",
        )
        c.showPage()
    c.save()


def main() -> None:
    pages = draw_pages()
    images_to_pdf(pages)
    print(PDF_OUT)
    print(f"pages: {len(pages)}")


if __name__ == "__main__":
    main()
