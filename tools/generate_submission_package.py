from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
PACKAGE_NAME = "学号+姓名"
SUBMISSION_DIR = ROOT / "submission" / PACKAGE_NAME
DOC_DIR = SUBMISSION_DIR / "doc"
ZIP_PATH = ROOT / "submission" / f"{PACKAGE_NAME}.zip"


def register_font() -> str:
    candidates = [
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf"),
    ]
    for font_path in candidates:
        if font_path.exists():
            pdfmetrics.registerFont(TTFont("ChineseFont", str(font_path)))
            return "ChineseFont"
    return "Helvetica"


FONT_NAME = register_font()


def styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "ChineseTitle",
            parent=base["Title"],
            fontName=FONT_NAME,
            fontSize=18,
            leading=24,
            alignment=1,
        ),
        "h2": ParagraphStyle(
            "ChineseH2",
            parent=base["Heading2"],
            fontName=FONT_NAME,
            fontSize=12,
            leading=16,
            spaceBefore=8,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "ChineseBody",
            parent=base["BodyText"],
            fontName=FONT_NAME,
            fontSize=9,
            leading=14,
            spaceAfter=4,
        ),
    }


def p(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text.replace("\n", "<br/>"), style)


def table(rows: list[list[str]], col_widths: list[float]) -> Table:
    s = styles()
    data = [[p(cell, s["body"]) for cell in row] for row in rows]
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAF0F8")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#8B9BB4")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return t


def make_design_doc() -> None:
    s = styles()
    doc = SimpleDocTemplate(
        str(DOC_DIR / "说明文档.pdf"),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
    )

    story = [
        p("基于回合制的原神元素反应战斗模拟系统", s["title"]),
        Spacer(1, 6),
        p(
            "本项目参考原神及七圣召唤的战斗思路，实现一个简化的 Python 面向对象战斗系统。"
            "玩家队伍包含两个可操作角色，每回合只有一个角色出战，玩家每回合只能选择普攻、元素战技、"
            "元素爆发或切换角色中的一个行动。敌人血量较高，但只能进行普通攻击。敌人生命值降为 0 时战斗结束。",
            s["body"],
        ),
        p("类与职责", s["h2"]),
        table(
            [
                ["类名", "主要成员变量", "主要成员函数", "职责"],
                [
                    "CombatUnit",
                    "name, max_hp, hp, base_attack, element, element_aura, defense, shield",
                    "take_damage(), apply_element(), add_shield(), is_alive(), end_turn()",
                    "抽象父类，定义所有战斗单位共有的血量、攻击、元素附着、护盾和受伤逻辑。",
                ],
                [
                    "PlayableCharacter",
                    "max_energy, energy",
                    "normal_attack(), element_skill(), element_burst(), gain_energy(), can_use_burst()",
                    "玩家角色类，血量较低但行动方式更丰富；普攻获得 2 点能量，元素战技获得 1 点能量。",
                ],
                [
                    "Enemy",
                    "frozen",
                    "normal_attack(), set_frozen()",
                    "敌人类，生命值较高，玩家行动后进行普通攻击；被冻结时跳过一次行动。",
                ],
                [
                    "Team",
                    "characters, active_index",
                    "get_active_character(), get_standby_character(), switch_character(), is_alive()",
                    "管理两个玩家角色，记录当前出战角色并完成切换角色逻辑。",
                ],
                [
                    "ReactionSystem",
                    "CRYSTALLIZE_ELEMENTS",
                    "trigger_reaction(), calculate_damage(), calculate_new_aura(), apply_reaction_effect()",
                    "独立处理元素反应，只保留火、水、雷、冰、岩，去除草、风及相关反应。",
                ],
                [
                    "BattleSystem",
                    "player_team, enemy, reaction_system, turn_count",
                    "execute_player_action(), execute_enemy_action(), run_turn(), is_battle_over(), winner()",
                    "战斗流程控制类，保证每回合只能执行一个玩家行动，并在敌人存活时触发敌方行动。",
                ],
            ],
            [31 * mm, 39 * mm, 55 * mm, 52 * mm],
        ),
        p("继承关系与设计模式", s["h2"]),
        p(
            "CombatUnit 是抽象父类，PlayableCharacter 和 Enemy 继承它，共用生命值、基础攻击、元素附着、护盾、"
            "防御下降等状态处理。ReactionSystem 采用策略集中管理的方式，将元素反应判断与角色行为解耦。"
            "BattleSystem 作为控制器协调 Team、Enemy 和 ReactionSystem，体现了面向对象中的封装、继承和组合关系。",
            s["body"],
        ),
        p("元素反应规则", s["h2"]),
        p(
            "系统实现火、水、雷、冰、岩五种元素。蒸发和融化使用倍率伤害；超载、感电、超导提供额外伤害；"
            "冻结使敌人跳过一次普通攻击；结晶为当前角色生成护盾。该实现为教学用途的简化模型，未实现真实游戏中的元素量、"
            "附着冷却、抗性区、元素精通等复杂机制。",
            s["body"],
        ),
        PageBreak(),
        p("UML 类图", s["title"]),
        Spacer(1, 8),
        table(
            [
                ["关系", "说明"],
                ["CombatUnit <|-- PlayableCharacter", "玩家角色继承战斗单位父类。"],
                ["CombatUnit <|-- Enemy", "敌人继承战斗单位父类。"],
                ["Team o-- PlayableCharacter", "队伍组合两个玩家角色，并维护出战角色下标。"],
                ["BattleSystem --> Team", "战斗系统通过队伍获取当前出战角色。"],
                ["BattleSystem --> Enemy", "战斗系统判断敌人状态并调用敌人行动。"],
                ["BattleSystem --> ReactionSystem", "战斗系统将元素反应结算委托给反应系统。"],
                ["PlayableCharacter ..> ReactionSystem", "元素战技和元素爆发依赖反应系统计算最终伤害。"],
            ],
            [65 * mm, 110 * mm],
        ),
        Spacer(1, 10),
        p("Mermaid UML 源码", s["h2"]),
        p(
            "classDiagram<br/>"
            "CombatUnit &lt;|-- PlayableCharacter<br/>"
            "CombatUnit &lt;|-- Enemy<br/>"
            "Team \"1\" o-- \"2\" PlayableCharacter<br/>"
            "BattleSystem --&gt; Team<br/>"
            "BattleSystem --&gt; Enemy<br/>"
            "BattleSystem --&gt; ReactionSystem<br/>"
            "PlayableCharacter ..&gt; ReactionSystem",
            s["body"],
        ),
        p("运行说明", s["h2"]),
        p(
            "项目根目录保留 main.py，所有类实现放在 src 文件夹中。运行 python main.py 后，程序会执行预设回合脚本，"
            "展示角色切换、元素附着、蒸发反应、能量获取、元素爆发、敌人反击和战斗结束判断。",
            s["body"],
        ),
    ]
    doc.build(story)


def make_ai_record_doc() -> None:
    s = styles()
    doc = SimpleDocTemplate(
        str(DOC_DIR / "AI辅助记录.pdf"),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
    )
    rows = [
        ["序号", "对话内容", "形成的设计结果"],
        ["1", "询问是否可以参考 Better Genshin Impact 项目完成作业。", "确定不直接复制源码，而是参考其战斗与自动化系统的架构思路。"],
        ["2", "读取作业要求 PDF，确认需要 4 个以上类、继承关系、设计模式、main.py 调用 src。", "确定作业交付结构为 main.py、src、doc。"],
        ["3", "提出最初父类 CombatUnit，并包含 name、max_hp、hp、normal_attack。", "补充 base_attack、element、element_aura、defense、shield 等公共属性。"],
        ["4", "设计 PlayableCharacter 子类，包含 element、energy、elemental_burst。", "将 element 放入父类，将 energy 和 max_energy 放入角色类。"],
        ["5", "确认元素反应单独成类。", "新增 ReactionSystem，避免反应规则写入角色类。"],
        ["6", "讨论 1v1 场景下元素附着是否有意义。", "确定采用双角色队伍对单敌人的模式，便于通过切换角色触发反应。"],
        ["7", "设定 Team 中有两个 character，一个出战，一个待命。", "新增 Team 类，包含 active_index、switch_character() 等方法。"],
        ["8", "每回合只能选择普攻、元素战技、元素爆发、切换角色中的一个行动。", "新增 ActionType 枚举，并由 BattleSystem 控制每回合行动。"],
        ["9", "补充敌人会行动但只有 normal_attack，血量更高。", "Enemy 继承 CombatUnit，并实现普通攻击和冻结跳过行动。"],
        ["10", "调整能量规则：普攻获取能量大于元素战技。", "设置普通攻击获得 2 点能量，元素战技获得 1 点能量。"],
        ["11", "去除草元素、风元素及相关反应。", "Element 枚举只保留 Pyro、Hydro、Electro、Cryo、Geo。"],
        ["12", "要求按照当前设计生成代码并打包。", "生成 src 下各类实现、main.py 演示程序、说明文档和 AI 辅助记录。"],
    ]
    story = [
        p("AI 辅助架构设计与程序编写记录", s["title"]),
        Spacer(1, 6),
        p(
            "以下记录展示了从选题、架构设计到代码实现的递进过程。AI 主要用于辅助梳理类职责、继承关系、"
            "元素反应规则和项目目录结构，最终代码根据讨论后的设计逐步实现。",
            s["body"],
        ),
        table(rows, [12 * mm, 79 * mm, 82 * mm]),
    ]
    doc.build(story)


def stage_files() -> None:
    DOC_DIR.mkdir(parents=True, exist_ok=True)
    (SUBMISSION_DIR / "src").mkdir(parents=True, exist_ok=True)

    shutil.copy2(ROOT / "main.py", SUBMISSION_DIR / "main.py")
    for source in (ROOT / "src").glob("*.py"):
        shutil.copy2(source, SUBMISSION_DIR / "src" / source.name)


def zip_submission() -> None:
    ZIP_PATH.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(SUBMISSION_DIR.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(SUBMISSION_DIR.parent))


def main() -> None:
    stage_files()
    make_design_doc()
    make_ai_record_doc()
    zip_submission()
    print(ZIP_PATH)


if __name__ == "__main__":
    main()
