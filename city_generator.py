#!/usr/bin/env python3
"""Oriental Cyber City Generator 1.1.0.

Generate deterministic Oriental cyberpunk cities: SVG skylines and district
maps, 24 solar terms, traditional Chinese color palettes, neighborhoods,
buildings, residents/NPCs, festivals, economy & energy systems, storylines,
bilingual AI image/video prompts, short-video storyboards, interactive HTML
cards, and Markdown/JSON/CSV exports.

Offline and dependency-free (Python 3.11+ standard library only).
Same seed + same parameters always produce the same city.

Design inspiration (ideas only; no code, text, or assets copied):
- processing/p5.js: parameter-driven creative coding and composition.
- Azgaar/Fantasy-Map-Generator: layered, customizable interactive maps.
- williamngan/pts: geometric, vector-first visual systems.
- zerosoul/chinese-colors: traditional Chinese color culture.
- meodai/poline and SimeonGriggs/tints.dev: perceptually ordered palettes
  and lightness ladders.
- josauder/procedural_city_generation: procedural city generation.
- Megacosm-Generator: city / NPC / legend setting generation.
See docs/inspiration.md for details.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import random
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

__version__ = "1.1.0"
VERSION = __version__

# ---------------------------------------------------------------------------
# Catalogs: districts, seasons, weather
# ---------------------------------------------------------------------------

DISTRICTS = {
    "changan": {
        "title": "未来长安",
        "title_en": "Future Chang'an",
        "motifs": "唐制屋檐、朱红立柱、青铜纹样与空中连廊",
        "motifs_en": "Tang-dynasty eaves, vermilion pillars, bronze patterns, sky bridges",
        "landmarks": ["大明宫数据穹顶", "曲江全息湖", "丝路空港"],
        "transport": ["磁悬浮胡旋列车", "低空丝路飞舟", "地下朱雀快线"],
        "architecture": ["重檐塔楼", "坊市院落", "空中连廊", "穹顶市集"],
        "industries": ["丝路贸易", "文化遗产数字化", "低空物流", "沉浸式演艺"],
        "energy": ["曲江水电", "屋顶光伏瓦", "地热井群", "储能灯塔"],
        "festival": "上元灯会·全息巡游",
        "motto": "万国衣冠，星港灯火",
        "palette": ["朱红", "明黄", "石青", "月白", "玄黑"],
    },
    "jiangnan": {
        "title": "赛博江南",
        "title_en": "Cyber Jiangnan",
        "motifs": "白墙黛瓦、石拱桥、全息水巷与雨幕灯影",
        "motifs_en": "white walls, dark tiles, stone arch bridges, holographic water lanes",
        "landmarks": ["云端园林", "数字运河", "听雨数据塔"],
        "transport": ["智能乌篷船", "水巷无人摆渡车", "雨幕轻轨"],
        "architecture": ["临水骑楼", "园林叠楼", "桥上茶馆", "雨幕回廊"],
        "industries": ["水乡文旅", "丝绸智能织造", "水质传感", "园林机器人"],
        "energy": ["运河潮汐能", "雨水回收发电", "屋顶光伏瓦", "湿地储能"],
        "festival": "听雨节·水巷灯影",
        "motto": "烟雨入城，灯影成河",
        "palette": ["黛青", "月白", "烟灰", "水绿", "藕荷"],
    },
    "dunhuang": {
        "title": "敦煌星港",
        "title_en": "Dunhuang Starport",
        "motifs": "飞天飘带、藻井穹顶、矿物色彩与沙漠空港",
        "motifs_en": "flying-apsara ribbons, caisson ceilings, mineral pigments, desert spaceport",
        "landmarks": ["莫高星港", "飞天轨道环", "鸣沙能源阵列"],
        "transport": ["沙海磁浮列车", "壁画巡游艇", "近地轨道接驳舱"],
        "architecture": ["藻井穹顶", "崖壁栈楼", "沙漠空港塔", "壁画长廊"],
        "industries": ["壁画修复", "航天接驳", "沙漠光伏", "矿物颜料工坊"],
        "energy": ["鸣沙光伏阵列", "风沙涡轮", "熔盐储热", "轨道微波输电"],
        "festival": "飞天节·壁画苏醒夜",
        "motto": "大漠孤烟，星河入画",
        "palette": ["石青", "石绿", "赭石", "土红", "鎏金"],
    },
    "shanhai": {
        "title": "山海云城",
        "title_en": "Shanhai Cloud City",
        "motifs": "层叠山峦、云端栈道、榫卯塔楼与全息瀑布",
        "motifs_en": "layered peaks, cloud plank roads, mortise-and-tenon towers, holographic waterfalls",
        "landmarks": ["昆仑云梯", "山海生物档案馆", "悬空瀑布电站"],
        "transport": ["云端缆车", "峡谷飞行器", "山体垂直电梯"],
        "architecture": ["悬空栈楼", "榫卯塔楼", "云端书院", "瀑布观景台"],
        "industries": ["生态档案", "山地救援无人机", "云端教育", "高山农业"],
        "energy": ["悬空瀑布电站", "山风涡轮", "云雾集水", "地热井群"],
        "festival": "山海节·异兽巡游",
        "motto": "山海有灵，云端有城",
        "palette": ["竹青", "霜白", "墨黑", "朱砂", "天青"],
    },
    "luoyang": {
        "title": "牡丹洛阳",
        "title_en": "Peony Luoyang",
        "motifs": "牡丹花纹、龙门石刻光影、隋唐建筑与智能花市",
        "motifs_en": "peony patterns, Longmen grotto light-play, Sui-Tang architecture, smart flower markets",
        "landmarks": ["牡丹基因花园", "龙门全息长廊", "洛水能源桥"],
        "transport": ["花市巡游车", "洛水飞桥", "牡丹季专列"],
        "architecture": ["花市长廊", "石刻光影墙", "隋唐坊楼", "温室穹顶"],
        "industries": ["牡丹育种", "花市电商", "石刻数字化", "香氛科技"],
        "energy": ["洛水水电", "花田光伏", "地热井群", "储能灯塔"],
        "festival": "牡丹花会·夜放洛阳",
        "motto": "唯有牡丹真国色，今朝开在云端",
        "palette": ["牡丹红", "藕荷", "月白", "柳绿", "鎏金"],
    },
    "chengdu": {
        "title": "蜀都云城",
        "title_en": "Shudu Cloud City",
        "motifs": "竹编结构、盖碗茶空间、蜀锦纹样与空中茶馆",
        "motifs_en": "bamboo-weave structures, gaiwan tea spaces, Shu brocade patterns, sky teahouses",
        "landmarks": ["蜀锦数据塔", "熊猫生态穹顶", "锦江全息夜市"],
        "transport": ["竹影轻轨", "锦江夜游艇", "低空茶馆接驳车"],
        "architecture": ["竹编塔楼", "空中茶馆", "锦纹幕墙", "生态穹顶"],
        "industries": ["蜀锦织造", "茶文化体验", "生态保育", "夜市经济"],
        "energy": ["锦江水电", "竹林碳汇", "屋顶光伏瓦", "湿地储能"],
        "festival": "盖碗茶节·锦江夜宴",
        "motto": "巴适得很，云端喝茶",
        "palette": ["竹青", "茶褐", "米白", "蜀锦红", "黛青"],
    },
}

SEASONS = {
    "spring": ("春", "新芽、细雨与淡粉花影"),
    "summer": ("夏", "荷花、暴雨后的霓虹倒影与浓绿树冠"),
    "autumn": ("秋", "银杏、桂花香气可视化光粒与金色晚霞"),
    "winter": ("冬", "薄雪、冰晶屋檐与暖黄窗光"),
}

WEATHERS = {
    "clear": "晴空与高空云带",
    "rain": "细雨、湿润街道与霓虹倒影",
    "fog": "晨雾、半透明山水投影与柔和轮廓光",
    "snow": "小雪、冰晶粒子与屋檐积雪",
    "sunset": "紫粉晚霞与建筑边缘的金色轮廓光",
}

# ---------------------------------------------------------------------------
# 24 solar terms (二十四节气)
# key, name, season, approximate date, phenology, city event, weather bias
# ---------------------------------------------------------------------------

SOLAR_TERMS = [
    ("lichun", "立春", "spring", "2月3-5日", "东风解冻，蛰虫始振", "迎春灯市开市，城市园丁播撒智能种子", "clear"),
    ("yushui", "雨水", "spring", "2月18-20日", "獭祭鱼，鸿雁来", "运河水位监测站开放日，雨幕轻轨首班加开", "rain"),
    ("jingzhe", "惊蛰", "spring", "3月5-7日", "桃始华，仓庚鸣", "春雷唤醒全息山水，生态穹顶放飞传粉无人机", "rain"),
    ("chunfen", "春分", "spring", "3月20-22日", "玄鸟至，雷乃发声", "昼夜平分庆典，城市灯光一半暖黄一半霓虹青", "clear"),
    ("qingming", "清明", "spring", "4月4-6日", "桐始华，田鼠化为鴽", "数字祭扫与踏青专列，柳堤全息风筝会", "rain"),
    ("guyu", "谷雨", "spring", "4月19-21日", "萍始生，鸣鸠拂其羽", "新茶上市，空中茶馆举办谷雨茶会", "rain"),
    ("lixia", "立夏", "summer", "5月5-7日", "蝼蝈鸣，蚯蚓出", "夏夜市集开幕，荷塘冷却系统启动", "clear"),
    ("xiaoman", "小满", "summer", "5月20-22日", "苦菜秀，靡草死", "麦田光伏进入丰收模式，城市粮仓开放参观", "clear"),
    ("mangzhong", "芒种", "summer", "6月5-7日", "螳螂生，鵙始鸣", "农忙机器人下田，梅雨预警系统上线", "rain"),
    ("xiazhi", "夏至", "summer", "6月21-22日", "鹿角解，蝉始鸣", "最长白昼庆典，日晷广场全天光影秀", "sunset"),
    ("xiaoshu", "小暑", "summer", "7月6-8日", "温风至，蟋蟀居壁", "纳凉夜市与冰镇酸梅汤自动售卖季", "clear"),
    ("dashu", "大暑", "summer", "7月22-24日", "腐草为萤，土润溽暑", "萤火虫全息秀，城市降温雾森全开", "rain"),
    ("liqiu", "立秋", "autumn", "8月7-9日", "凉风至，白露降", "秋日市集开幕，银杏大道开始变色", "clear"),
    ("chushu", "处暑", "autumn", "8月22-24日", "鹰乃祭鸟，天地始肃", "暑气退散夜跑，屋顶农场秋收预告", "sunset"),
    ("bailu", "白露", "autumn", "9月7-9日", "鸿雁来，玄鸟归", "晨雾观景台开放，芦苇湿地候鸟监测季", "fog"),
    ("qiufen", "秋分", "autumn", "9月22-24日", "雷始收声，蛰虫坯户", "丰收庆典与昼夜平分灯光秀", "sunset"),
    ("hanlu", "寒露", "autumn", "10月8-9日", "鸿雁来宾，雀入大水为蛤", "菊花展与温酒夜市，城市供暖预热", "fog"),
    ("shuangjiang", "霜降", "autumn", "10月23-24日", "豺乃祭兽，草木黄落", "霜花玻璃艺术节，柿子市集开市", "clear"),
    ("lidong", "立冬", "winter", "11月7-8日", "水始冰，地始冻", "冬藏市集与饺子机器人大赛", "clear"),
    ("xiaoxue", "小雪", "winter", "11月22-23日", "虹藏不见，天气上升地气下降", "初雪预报发布，屋檐融雪系统待命", "snow"),
    ("daxue", "大雪", "winter", "12月6-8日", "鹖鴠不鸣，虎始交", "雪国列车专线，冰雕全息展", "snow"),
    ("dongzhi", "冬至", "winter", "12月21-23日", "蚯蚓结，麋角解", "最长夜晚灯会，汤圆与饺子双城争霸", "snow"),
    ("xiaohan", "小寒", "winter", "1月5-7日", "雁北乡，鹊始巢", "冰上集市开幕，城市热力地图发布", "snow"),
    ("dahan", "大寒", "winter", "1月20-21日", "鸡乳，征鸟厉疾", "年货大集与春节倒计时灯光秀", "snow"),
]

SOLAR_TERM_INDEX = {t[0]: t for t in SOLAR_TERMS}

# ---------------------------------------------------------------------------
# Traditional Chinese colors (中国传统色) - name, hex, pinyin, usage note
# Hex values are common approximations used for design reference.
# ---------------------------------------------------------------------------

TRADITIONAL_COLORS = [
    ("朱红", "#FF4C00", "zhuhong", "宫墙、灯笼、节庆主色"),
    ("牡丹红", "#EE2A42", "mudanhong", "牡丹、花市、盛装"),
    ("蜀锦红", "#C81623", "shujinhong", "蜀锦、织物纹样"),
    ("土红", "#B35C44", "tuhong", "壁画矿物颜料、陶土"),
    ("朱砂", "#FF461F", "zhusha", "印章、点缀、警示光"),
    ("赭石", "#845A33", "zheshi", "壁画、山石、木构"),
    ("茶褐", "#5D3A1A", "chahe", "茶汤、竹木、沉稳底色"),
    ("明黄", "#FFB61E", "minghuang", "皇家建筑、丰收、灯火"),
    ("鎏金", "#EACD76", "liujin", "金属光泽、藻井、牌匾"),
    ("柳绿", "#AFDD22", "liulv", "春柳、新芽"),
    ("竹青", "#789262", "zhuqing", "竹林、清雅建筑"),
    ("石绿", "#16A951", "shilv", "壁画矿物绿、山水"),
    ("水绿", "#D4F2E7", "shuilv", "水巷、薄荷光、清凉感"),
    ("天青", "#B0D5DF", "tianqing", "雨过天青、瓷器、远山"),
    ("石青", "#1685A9", "shiqing", "壁画矿物蓝、深空"),
    ("黛青", "#426666", "daiqing", "远山、瓦当、江南"),
    ("烟灰", "#8A8D8F", "yanhui", "雾气、石桥、过渡色"),
    ("藕荷", "#E4C6D0", "ouhe", "荷花、柔光、晚霞边缘"),
    ("月白", "#D6ECF0", "yuebai", "月光、白墙、留白"),
    ("米白", "#F9F4DC", "mibai", "宣纸、米浆、暖白墙面"),
    ("霜白", "#E9F1F6", "shuangbai", "霜雪、清晨、冰晶"),
    ("墨黑", "#50616D", "mohei", "水墨、夜空层次"),
    ("玄黑", "#622A1D", "xuanhei", "玄色、深邃底色"),
    ("霓虹青", "#00F5D4", "nihongqing", "赛博光效（现代演绎）"),
]

COLOR_INDEX = {c[0]: c for c in TRADITIONAL_COLORS}

BUILDING_TYPES = [
    ("榫卯塔楼", "residential", "无钉榫卯结构与智能材料结合的高层住宅"),
    ("空中茶馆", "leisure", "悬挑于楼宇之间的盖碗茶空间"),
    ("藻井穹顶", "culture", "以敦煌藻井为灵感的穹顶展览空间"),
    ("坊市院落", "commercial", "唐制坊市格局的现代商业院落"),
    ("临水骑楼", "commercial", "临水而建、底层通透的骑楼街区"),
    ("壁画长廊", "culture", "可交互的数字壁画长廊"),
    ("生态穹顶", "ecology", "恒温恒湿的城市生态保育穹顶"),
    ("数据塔", "technology", "以传统纹样为发光线路的数据中心塔"),
    ("夜市长街", "commercial", "全天候智能夜市与非遗摊位"),
    ("云端书院", "education", "高空书院与全息课堂"),
    ("能源灯塔", "energy", "集储能、照明与导航于一体的灯塔"),
    ("空港驿站", "transport", "低空飞行器起降与换乘驿站"),
    ("园林叠楼", "leisure", "把园林叠山理水搬上立面的建筑"),
    ("石刻光影墙", "culture", "石刻纹样与投影光影结合的文化墙"),
    ("竹编塔楼", "residential", "竹编肌理幕墙的生态住宅"),
    ("温室花市", "ecology", "智能温室与花卉交易市场"),
]

NEIGHBORHOOD_FUNCTIONS = [
    ("文化坊", "culture", "#7c5cff"),
    ("市集坊", "commercial", "#f4b942"),
    ("栖居坊", "residential", "#00c2a8"),
    ("工坊区", "industry", "#ff7ab6"),
    ("学宫区", "education", "#4cc9f0"),
    ("生态苑", "ecology", "#80ed99"),
    ("空港区", "transport", "#ffd166"),
    ("能源区", "energy", "#ef476f"),
    ("水巷区", "leisure", "#48cae4"),
]

SURNAMES = ["李", "王", "张", "刘", "陈", "杨", "黄", "周", "吴", "徐", "孙", "胡", "朱", "高", "林", "何", "郭", "马", "罗", "梁"]
GIVEN_NAMES = ["子墨", "清晏", "长安", "云舒", "星野", "听雨", "怀瑾", "望舒", "知遥", "南乔", "既白", "未央", "青梧", "疏影", "明澈", "栖迟", "归远", "临渊", "采薇", "昭昭"]
OCCUPATIONS = [
    "壁画修复师", "低空飞舟邮差", "空中茶馆说书人", "榫卯结构建筑师",
    "非遗手艺人", "全息山水园丁", "夜市摊主", "城市记忆档案员",
    "牡丹育种师", "蜀锦织造师", "运河水质监测员", "星港调度员",
    "节气预报员", "传统色配色师", "古建筑数字化工程师", "熊猫生态保育员",
]
TRAITS = ["温和而执着", "好奇心旺盛", "慢条斯理", "雷厉风行", "幽默健谈", "沉静内敛", "浪漫多情", "严谨细致"]
DREAMS = [
    "让一幅千年壁画在星港上空重新亮起",
    "绘制一张属于这座城市的二十四节气地图",
    "把祖传手艺做成全城人都能体验的互动展",
    "在最高的那座塔上开一间看晚霞的茶馆",
    "修复一段被城市遗忘的记忆并送回主人身边",
    "培育一株能在霓虹灯下开花的牡丹",
    "写一本记录普通人日常的城市志",
    "让每个街区都有一棵会讲故事的树",
]
QUOTES = [
    "城市再未来，也要记得回家的路。",
    "节气到了，花自然会开。",
    "老手艺不怕新机器，怕的是没人看。",
    "灯火亮起来，城市就有了心跳。",
    "山水不在远方，在楼宇之间。",
    "慢一点，茶还热着。",
]

# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class CityPack:
    name: str
    district: str
    district_key: str
    season: str
    weather: str
    seed: int
    landmarks: list[str]
    transport: list[str]
    resident: str
    story_hook: str
    image_prompt: str
    video_prompt: str
    negative_prompt: str
    douyin_caption: str
    svg: str
    # --- 1.0.0 additions (defaults keep old construction working) ---
    version: str = VERSION
    motto: str = ""
    solar_term: dict = field(default_factory=dict)
    palette: list[dict] = field(default_factory=list)
    neighborhoods: list[dict] = field(default_factory=list)
    buildings: list[dict] = field(default_factory=list)
    npcs: list[dict] = field(default_factory=list)
    festivals: list[dict] = field(default_factory=list)
    economy: dict = field(default_factory=dict)
    storyline: list[dict] = field(default_factory=list)
    storyboard: list[dict] = field(default_factory=list)
    image_prompt_en: str = ""
    video_prompt_en: str = ""
    map_svg: str = ""
    ratio: str = "16:9"
    duration: int = 10
    season_key: str = "spring"
    weather_key: str = "rain"


def _rng(seed: int, salt: str = "") -> random.Random:
    digest = hashlib.sha256(f"{seed}:{salt}".encode()).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def _shares(rng: random.Random, labels: list[str]) -> dict[str, int]:
    """Deterministic percentage shares that always sum to 100."""
    weights = [rng.randint(8, 40) for _ in labels]
    total = sum(weights)
    shares = [max(1, round(w * 100 / total)) for w in weights]
    diff = 100 - sum(shares)
    idx = shares.index(max(shares))
    shares[idx] += diff
    return dict(zip(labels, shares))


def get_solar_term(key: str | None, season_key: str, seed: int) -> tuple:
    if key:
        if key not in SOLAR_TERM_INDEX:
            raise ValueError(f"unknown solar term: {key}")
        return SOLAR_TERM_INDEX[key]
    candidates = [t for t in SOLAR_TERMS if t[2] == season_key]
    return candidates[_rng(seed, "solar-term").randrange(len(candidates))]


def build_palette(district_key: str, seed: int) -> list[dict]:
    names = list(DISTRICTS[district_key]["palette"])
    rng = _rng(seed, f"palette:{district_key}")
    extras = [c[0] for c in TRADITIONAL_COLORS if c[0] not in names]
    rng.shuffle(extras)
    names = names + extras[:1]
    roles = ["主色", "辅色", "点缀色", "留白/底色", "夜色/深色", "惊喜色"]
    palette = []
    for i, name in enumerate(names):
        _, hex_value, pinyin, usage = COLOR_INDEX[name]
        palette.append({
            "name": name, "hex": hex_value, "pinyin": pinyin,
            "role": roles[i % len(roles)], "usage": usage,
        })
    return palette


def build_neighborhoods(district_key: str, seed: int) -> list[dict]:
    info = DISTRICTS[district_key]
    rng = _rng(seed, f"neighborhoods:{district_key}")
    functions = list(NEIGHBORHOOD_FUNCTIONS)
    rng.shuffle(functions)
    chosen = functions[:9]
    prefixes = ["朱雀", "青龙", "白虎", "玄武", "麒麟", "凤凰", "锦鲤", "云栖", "听雪", "望月", "栖凤", "临渊"]
    rng.shuffle(prefixes)
    neighborhoods = []
    for i, (func_name, func_key, color) in enumerate(chosen):
        building_pool = [b for b in BUILDING_TYPES if b[1] == func_key] or BUILDING_TYPES
        buildings = rng.sample(building_pool, k=min(2, len(building_pool)))
        neighborhoods.append({
            "id": f"N{i+1}",
            "name": f"{prefixes[i]}{func_name}",
            "function": func_name,
            "function_key": func_key,
            "color": color,
            "grid": {"row": i // 3, "col": i % 3},
            "population_wan": round(rng.uniform(2.5, 18.0), 1),
            "buildings": [b[0] for b in buildings],
            "landmark": info["landmarks"][i % len(info["landmarks"])] if i < 3 else buildings[0][0],
            "description": f"以{buildings[0][0]}为核心的{func_name}，融合{info['motifs'].split('、')[0]}与智能城市系统。",
        })
    return neighborhoods


def build_buildings(district_key: str, neighborhoods: list[dict], seed: int) -> list[dict]:
    rng = _rng(seed, f"buildings:{district_key}")
    buildings = []
    seen: set[str] = set()
    for hood in neighborhoods:
        for name in hood["buildings"]:
            if name in seen:
                continue
            seen.add(name)
            catalog = next(b for b in BUILDING_TYPES if b[0] == name)
            buildings.append({
                "name": name,
                "category": catalog[1],
                "description": catalog[2],
                "neighborhood": hood["name"],
                "height_m": rng.choice([48, 66, 88, 108, 128, 168, 208, 288]),
                "energy_rating": rng.choice(["A+", "A", "A", "B+"]),
            })
    return buildings


def build_npcs(neighborhoods: list[dict], seed: int, count: int = 5) -> list[dict]:
    if count < 1:
        raise ValueError("npc_count must be >= 1")
    rng = _rng(seed, "npcs")
    npcs, used = [], set()
    for _ in range(count):
        for _attempt in range(50):
            name = rng.choice(SURNAMES) + rng.choice(GIVEN_NAMES)
            if name not in used:
                break
        used.add(name)
        npcs.append({
            "name": name,
            "age": rng.randint(19, 72),
            "occupation": rng.choice(OCCUPATIONS),
            "trait": rng.choice(TRAITS),
            "dream": rng.choice(DREAMS),
            "quote": rng.choice(QUOTES),
            "home": rng.choice(neighborhoods)["name"] if neighborhoods else "",
        })
    return npcs


def build_festivals(district_key: str, solar_term: tuple, seed: int) -> list[dict]:
    info = DISTRICTS[district_key]
    rng = _rng(seed, f"festivals:{district_key}")
    others = [t for t in SOLAR_TERMS if t[0] != solar_term[0]]
    rng.shuffle(others)
    festivals = [{
        "name": info["festival"], "when": "城市庆典日",
        "description": f"{info['title']}最盛大的节日，{info['landmarks'][0]}周边灯火通明，{info['transport'][0]}彻夜运行。",
    }, {
        "name": f"{solar_term[1]}·城市事件", "when": solar_term[3],
        "description": solar_term[5] + "。",
    }]
    for term in others[:2]:
        festivals.append({
            "name": f"{term[1]}市集", "when": term[3],
            "description": term[5] + "。",
        })
    return festivals


def build_economy(district_key: str, neighborhoods: list[dict], seed: int) -> dict:
    info = DISTRICTS[district_key]
    rng = _rng(seed, f"economy:{district_key}")
    population = round(sum(n["population_wan"] for n in neighborhoods), 1)
    return {
        "population_wan": population,
        "industries_share_percent": _shares(rng, list(info["industries"])),
        "energy_mix_percent": _shares(rng, list(info["energy"])),
        "tech_level": rng.randint(72, 96),
        "green_index": rng.randint(68, 95),
        "happiness_index": rng.randint(70, 94),
        "night_economy_index": rng.randint(65, 98),
        "note": "虚构设定数值，仅用于世界观与短视频文案，不代表真实城市数据。",
    }


def build_storyline(name: str, district_key: str, npcs: list[dict],
                    solar_term: tuple, festivals: list[dict]) -> list[dict]:
    info = DISTRICTS[district_key]
    hero = npcs[0] if npcs else {"name": "无名旅人", "occupation": "旅人", "dream": "看遍这座城"}
    return [
        {"act": "第一幕·入城", "title": f"{solar_term[1]}之夜",
         "summary": f"{hero['name']}（{hero['occupation']}）在{solar_term[1]}抵达{name}，{solar_term[4]}，整座{info['title']}在灯火中苏醒。"},
        {"act": "第二幕·相遇", "title": info["landmarks"][0],
         "summary": f"在{info['landmarks'][0]}，{hero['name']}发现一段被城市遗忘的记忆，决定乘{info['transport'][0]}穿越街区寻找主人。"},
        {"act": "第三幕·穿城", "title": "九坊灯火",
         "summary": "旅程穿过文化坊、市集坊与水巷区，每位居民都留下一条线索，城市的节气系统随之逐一点亮。"},
        {"act": "第四幕·庆典", "title": festivals[0]["name"],
         "summary": f"庆典之夜，记忆被送回主人身边，全息山水在楼宇间展开，{hero['name']}离梦想又近了一步：{hero['dream']}。"},
        {"act": "尾声·留白", "title": info["motto"],
         "summary": f"镜头拉开，{name}的灯火与星河相连。{info['motto']}。"},
    ]


def build_storyboard(name: str, district_key: str, npcs: list[dict],
                     solar_term: tuple, weather: str, duration: int = 10,
                     ratio: str = "16:9") -> list[dict]:
    if duration not in (10, 15, 30, 60):
        raise ValueError("duration must be one of 10, 15, 30, 60")
    info = DISTRICTS[district_key]
    hero = npcs[0]["name"] if npcs else "旅人"
    templates = [
        ("大全景", "低空推进", f"{name}天际线，{info['motifs']}，{weather}", "城市环境音+远处钟声"),
        ("中景", "跟随横移", f"{hero}走入{info['landmarks'][0]}，人群与灯火交错", "脚步声+市集人声"),
        ("特写", "缓慢推近", "手触碰发光的青铜纹样，记忆碎片亮起", "清脆铃音"),
        ("航拍", "沿塔楼上升", f"榫卯塔楼与{info['transport'][0]}交错穿行", "风声+引擎轻鸣"),
        ("中近景", "轻微环绕", f"{hero}在庆典人群中回头微笑，灯火映亮面庞", "欢呼声+传统乐器"),
        ("大全景", "缓慢拉开", "全息山水展开，城市灯火与星河相连，停留在完整构图", "音乐收束+钟声"),
    ]
    count = {10: 4, 15: 5, 30: 6, 60: 6}[duration]
    chosen = templates if count == 6 else [templates[0], templates[1], templates[3], templates[5]][:count] \
        if count == 4 else [templates[0], templates[1], templates[2], templates[3], templates[5]]
    segment = duration / len(chosen)
    shots = []
    for i, (shot_type, camera, visual, audio) in enumerate(chosen):
        start, end = round(i * segment, 1), round((i + 1) * segment, 1)
        shots.append({
            "shot": i + 1, "time": f"{start:g}—{end:g}秒",
            "shot_type": shot_type, "camera": camera,
            "visual": visual, "audio": audio,
            "prompt_zh": f"{ratio}，{shot_type}，{camera}，{visual}，{solar_term[1]}氛围，真实材质，无文字无水印",
            "prompt_en": f"{ratio}, {shot_type} shot, {camera} camera move, {info['title_en']}, "
                         f"{info['motifs_en']}, cinematic lighting, no text, no watermark",
        })
    return shots

# ---------------------------------------------------------------------------
# SVG rendering: skyline + district map
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Visual system 1.1.0
#
# Aesthetic references are product/design ideas only (see
# docs/inspiration.md): parameter-driven composition, layered cartography,
# geometric vector construction, traditional Chinese color, and perceptually
# ordered lightness ladders.  No code, text, or assets are copied.
#
# Design rules:
# * one clear focal landmark, generous sky, and three depth layers;
# * traditional colors are muted toward ink before use, never used as raw
#   candy fills;
# * warm windows are the main light source; neon is a sparing accent;
# * typography sits in negative space and never competes with the skyline.
# ---------------------------------------------------------------------------

SERIF = "'Noto Serif SC','Songti SC','STSong','SimSun',serif"
SANS = "'Noto Sans SC','PingFang SC','Microsoft YaHei',system-ui,sans-serif"

_WEATHER_SKY = {
    # top, middle, horizon, moon/sun, mist
    "clear":  ("#061222", "#14365c", "#8fb6c4", "#f4e3bd", "#d9e8ec"),
    "rain":   ("#08111f", "#1c2f47", "#557086", "#d8e2e4", "#b9cbd2"),
    "fog":    ("#0d151d", "#2b3b45", "#82939a", "#e6e2d4", "#cfd8d5"),
    "snow":   ("#0b1526", "#273d5c", "#93aeca", "#f1ead8", "#e3edf4"),
    "sunset": ("#150e2d", "#47235a", "#c96a68", "#f7c98b", "#e8b7b0"),
}

_DISTRICT_ACCENT = {
    "changan":  ("#c8452c", "#e0aa4e"),
    "jiangnan": ("#3f8f86", "#c9d8cf"),
    "dunhuang": ("#c98a3d", "#4d9a9c"),
    "shanhai":  ("#6f9a6a", "#d8e4d2"),
    "luoyang":  ("#c65d78", "#e3b7c2"),
    "chengdu":  ("#7a9a5b", "#c8b28a"),
}


def _rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _mix(a: str, b: str, t: float) -> str:
    """Mix two hex colors; t=0 returns a, t=1 returns b."""
    ar, ag, ab = _rgb(a)
    br, bg, bb = _rgb(b)
    return "#%02x%02x%02x" % (
        round(ar + (br - ar) * t),
        round(ag + (bg - ag) * t),
        round(ab + (bb - ab) * t),
    )


def _luminance(hex_color: str) -> float:
    r, g, b = _rgb(hex_color)
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255


def _theme(district_key: str, weather_key: str, palette: list[dict] | None) -> dict:
    top, mid, horizon, moon, mist = _WEATHER_SKY[weather_key]
    accent, secondary = _DISTRICT_ACCENT[district_key]
    if palette:
        # Let the generated traditional palette tint the curated accent,
        # but keep it muted toward ink so it never turns fluorescent.
        accent = _mix(accent, palette[0]["hex"], 0.35)
        secondary = _mix(secondary, palette[1]["hex"], 0.30)
    accent = _mix(accent, "#1a1420", 0.18)
    return {
        "top": top, "mid": mid, "horizon": horizon, "moon": moon, "mist": mist,
        "accent": accent, "secondary": secondary,
        "far": _mix(_mix(mid, horizon, 0.22), "#0a101d", 0.28),
        "mid_building": _mix(top, mid, 0.55),
        "fg_building": _mix(top, "#050a14", 0.55),
        "roof": _mix(accent, "#120d16", 0.52),
        "window": "#ffd9a0",
        "ink": "#0a101d",
        "paper": "#f3ead8",
    }


def _ridge(rng: random.Random, w: float, base: float, amp: float, points: int = 9) -> str:
    xs = [w * i / (points - 1) for i in range(points)]
    ys = [base - rng.uniform(0.25, 1.0) * amp for _ in xs]
    ys[0] = base - amp * 0.35
    ys[-1] = base - amp * 0.45
    d = f"M{xs[0]:.0f} {base:.0f} L{xs[0]:.0f} {ys[0]:.0f}"
    for i in range(1, points):
        mx = (xs[i - 1] + xs[i]) / 2
        d += f" Q{mx:.0f} {min(ys[i - 1], ys[i]) - amp * 0.12:.0f} {xs[i]:.0f} {ys[i]:.0f}"
    return d + f" L{w:.0f} {base:.0f} Z"


def _roof(x: float, y: float, w: float, kind: str, color: str, edge: str) -> str:
    """Chinese roof silhouettes: double eave, hip, dome, spire, stepped."""
    cx = x + w / 2
    if kind == "dome":
        return (f'<path d="M{x-4:.0f} {y:.0f} A{w/2+4:.0f} {w*0.42:.0f} 0 0 1 {x+w+4:.0f} {y:.0f} Z" '
                f'fill="{color}"/><path d="M{x-4:.0f} {y:.0f} A{w/2+4:.0f} {w*0.42:.0f} 0 0 1 {x+w+4:.0f} {y:.0f}" '
                f'fill="none" stroke="{edge}" stroke-width="1.6" stroke-opacity=".65"/>'
                f'<line x1="{cx:.0f}" y1="{y-w*0.42:.0f}" x2="{cx:.0f}" y2="{y-w*0.42-16:.0f}" stroke="{edge}" stroke-width="2"/>'
                f'<circle cx="{cx:.0f}" cy="{y-w*0.42-19:.0f}" r="3.2" fill="{edge}"/>')
    if kind == "spire":
        return (f'<path d="M{x-5:.0f} {y:.0f} L{cx:.0f} {y-w*0.52:.0f} L{x+w+5:.0f} {y:.0f} Z" fill="{color}"/>'
                f'<path d="M{x-5:.0f} {y:.0f} L{cx:.0f} {y-w*0.52:.0f} L{x+w+5:.0f} {y:.0f}" fill="none" '
                f'stroke="{edge}" stroke-width="1.6" stroke-opacity=".6"/>')
    if kind == "stepped":
        return (f'<rect x="{x-3:.0f}" y="{y-9:.0f}" width="{w+6:.0f}" height="9" fill="{color}"/>'
                f'<rect x="{x+w*0.16:.0f}" y="{y-19:.0f}" width="{w*0.68:.0f}" height="10" fill="{color}"/>'
                f'<line x1="{x-3:.0f}" y1="{y-9:.0f}" x2="{x+w+3:.0f}" y2="{y-9:.0f}" stroke="{edge}" stroke-width="1.4" stroke-opacity=".55"/>')
    # double eave / hip: upturned corners, concave slope, ridge line
    lift = max(7.0, w * 0.10)
    peak = y - max(14.0, w * 0.24)
    return (
        f'<path d="M{x-w*0.10:.0f} {y-lift:.0f} Q{x+w*0.18:.0f} {y-lift*0.25:.0f} {cx-w*0.16:.0f} {peak:.0f} '
        f'L{cx+w*0.16:.0f} {peak:.0f} Q{x+w*0.82:.0f} {y-lift*0.25:.0f} {x+w*1.10:.0f} {y-lift:.0f} '
        f'L{x+w*0.96:.0f} {y+3:.0f} L{x+w*0.04:.0f} {y+3:.0f} Z" fill="{color}"/>'
        f'<path d="M{x-w*0.10:.0f} {y-lift:.0f} Q{x+w*0.18:.0f} {y-lift*0.25:.0f} {cx-w*0.16:.0f} {peak:.0f} '
        f'L{cx+w*0.16:.0f} {peak:.0f} Q{x+w*0.82:.0f} {y-lift*0.25:.0f} {x+w*1.10:.0f} {y-lift:.0f}" '
        f'fill="none" stroke="{edge}" stroke-width="1.7" stroke-opacity=".7"/>'
        f'<line x1="{cx-w*0.16:.0f}" y1="{peak:.0f}" x2="{cx+w*0.16:.0f}" y2="{peak:.0f}" '
        f'stroke="{edge}" stroke-width="2.4" stroke-opacity=".8"/>'
    )


def _building(rng: random.Random, x: float, base: float, w: float, h: float,
              fill: str, roof_color: str, edge: str, theme: dict,
              detail: float = 1.0, kind: str | None = None) -> str:
    y = base - h
    taper = w * 0.045
    parts = [
        f'<path d="M{x:.0f} {base:.0f} L{x+taper:.0f} {y:.0f} L{x+w-taper:.0f} {y:.0f} '
        f'L{x+w:.0f} {base:.0f} Z" fill="{fill}"/>',
        # lit side face for a hint of volume
        f'<path d="M{x+w*0.72:.0f} {base:.0f} L{x+w*0.72:.0f} {y+2:.0f} L{x+w-taper:.0f} {y:.0f} '
        f'L{x+w:.0f} {base:.0f} Z" fill="#ffffff" fill-opacity=".045"/>',
        f'<line x1="{x+taper:.0f}" y1="{y:.0f}" x2="{x:.0f}" y2="{base:.0f}" '
        f'stroke="{edge}" stroke-width="1.1" stroke-opacity=".28"/>',
    ]
    kind = kind or rng.choice(["eave", "eave", "hip", "dome", "spire", "stepped"])
    if detail >= 1.0 and h > 240 and rng.random() > 0.45:
        # setback crown breaks the plain-box silhouette
        cw = w * rng.uniform(.52, .72)
        ch = h * rng.uniform(.10, .16)
        parts.append(f'<rect x="{x+(w-cw)/2:.0f}" y="{y-ch:.0f}" width="{cw:.0f}" height="{ch:.0f}" fill="{fill}"/>')
        parts.append(_roof(x + (w - cw) / 2, y - ch, cw, rng.choice(["eave", "dome", "spire"]), roof_color, edge))
    parts.append(_roof(x + taper, y, w - 2 * taper, kind, roof_color, edge))
    if detail > 0.5:
        for fy in range(int(y + 34), int(base - 18), 42):
            parts.append(f'<line x1="{x+5:.0f}" y1="{fy}" x2="{x+w-5:.0f}" y2="{fy}" '
                         f'stroke="#ffffff" stroke-opacity=".045" stroke-width="1"/>')
    if detail >= 1.0 and rng.random() > 0.72:
        sx = x + w * rng.uniform(.18, .82)
        parts.append(f'<rect x="{sx-7:.0f}" y="{y+26:.0f}" width="14" height="{min(86,h*.28):.0f}" rx="3" '
                     f'fill="{theme["accent"]}" fill-opacity=".82"/>')
        for k in range(3):
            parts.append(f'<circle cx="{sx:.0f}" cy="{y+42+k*24:.0f}" r="2.6" fill="{theme["paper"]}" fill-opacity=".9"/>')
    if detail > 0:
        cols = max(2, int(w / 26))
        rows = max(3, int(h / 42))
        for r in range(rows):
            wy = y + 22 + r * (h - 40) / max(1, rows - 1)
            if wy > base - 14:
                continue
            for c in range(cols):
                if rng.random() > 0.40 * detail:
                    continue
                wx = x + w * (c + 0.5) / cols
                warm = rng.random() > 0.16
                color = theme["window"] if warm else theme["secondary"]
                parts.append(
                    f'<rect x="{wx-3:.0f}" y="{wy:.0f}" width="6" height="9" rx="1" '
                    f'fill="{color}" fill-opacity="{rng.uniform(.35,.92):.2f}"/>')
        # one restrained vertical light seam on some towers
        if rng.random() > 0.62 and h > 180:
            sx = x + w * rng.uniform(0.25, 0.75)
            parts.append(
                f'<line x1="{sx:.0f}" y1="{y+16:.0f}" x2="{sx:.0f}" y2="{base-10:.0f}" '
                f'stroke="{theme["secondary"]}" stroke-width="1.6" stroke-opacity=".5"/>')
    return "".join(parts)


def _landmark(rng: random.Random, district_key: str, cx: float, base: float,
              h: float, theme: dict) -> str:
    """One recognizable focal landmark per district."""
    fill, roof, edge = theme["fg_building"], theme["roof"], theme["secondary"]
    accent, window = theme["accent"], theme["window"]
    parts: list[str] = []
    if district_key in ("changan", "shanhai"):
        # Tiered pagoda / stacked tower.
        tiers = 5 if district_key == "changan" else 4
        tier_h = h / tiers
        for i in range(tiers):
            w = h * (0.40 - i * 0.048)
            y_base = base - i * tier_h
            body_h = tier_h * 0.78
            x = cx - w / 2
            parts.append(f'<rect x="{x:.0f}" y="{y_base-body_h:.0f}" width="{w:.0f}" height="{body_h:.0f}" fill="{fill}"/>')
            parts.append(_roof(x, y_base - body_h, w, "eave", roof, edge))
            for k in range(3):
                wx = cx + (k - 1) * w * 0.24
                parts.append(f'<rect x="{wx-3:.0f}" y="{y_base-body_h*0.62:.0f}" width="6" height="10" '
                             f'fill="{window}" fill-opacity="{rng.uniform(.55,.95):.2f}"/>')
            parts.append(f'<circle cx="{x-6:.0f}" cy="{y_base-body_h+8:.0f}" r="3" fill="{accent}"/>'
                         f'<circle cx="{x+w+6:.0f}" cy="{y_base-body_h+8:.0f}" r="3" fill="{accent}"/>'
                         f'<line x1="{cx:.0f}" y1="{y_base-body_h+6:.0f}" x2="{cx:.0f}" y2="{y_base-5:.0f}" '
                         f'stroke="{window}" stroke-width="2" stroke-opacity=".55"/>')
        top = base - h
        parts.append(f'<line x1="{cx:.0f}" y1="{top+6:.0f}" x2="{cx:.0f}" y2="{top-34:.0f}" stroke="{edge}" stroke-width="2.5"/>'
                     f'<circle cx="{cx:.0f}" cy="{top-40:.0f}" r="5" fill="{window}"/>'
                     f'<circle cx="{cx:.0f}" cy="{top-40:.0f}" r="13" fill="none" stroke="{accent}" stroke-opacity=".55"/>')
    elif district_key in ("dunhuang", "luoyang", "chengdu"):
        # Dome hall with orbital / petal ring.
        w = h * 0.52
        x, y = cx - w / 2, base - h * 0.72
        parts.append(f'<path d="M{x:.0f} {base:.0f} L{x+w*0.06:.0f} {y:.0f} L{x+w*0.94:.0f} {y:.0f} L{x+w:.0f} {base:.0f} Z" fill="{fill}"/>')
        parts.append(_roof(x + w * 0.06, y, w * 0.88, "dome", roof, edge))
        ring_y = y - w * 0.30
        parts.append(f'<ellipse cx="{cx:.0f}" cy="{ring_y:.0f}" rx="{w*0.72:.0f}" ry="{w*0.16:.0f}" '
                     f'fill="none" stroke="{accent}" stroke-width="2.4" stroke-opacity=".8"/>'
                     f'<ellipse cx="{cx:.0f}" cy="{ring_y:.0f}" rx="{w*0.86:.0f}" ry="{w*0.21:.0f}" '
                     f'fill="none" stroke="{edge}" stroke-width="1.2" stroke-dasharray="3 7" stroke-opacity=".6"/>')
        if district_key == "luoyang":  # peony petals around the dome
            for k in range(7):
                ang = -70 + k * 23
                px = cx + (w * 0.55) * (ang / 90)
                py = ring_y - 26 + abs(ang) * 0.35
                parts.append(f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="17" ry="9" '
                             f'transform="rotate({ang} {px:.0f} {py:.0f})" fill="{accent}" fill-opacity=".55"/>')
        for r in range(6):
            wy = y + 30 + r * (h * 0.72 - 55) / 5
            for c in range(5):
                if rng.random() > 0.45:
                    wx = x + w * (c + 0.5) / 5
                    parts.append(f'<rect x="{wx-3:.0f}" y="{wy:.0f}" width="6" height="10" fill="{window}" '
                                 f'fill-opacity="{rng.uniform(.4,.9):.2f}"/>')
        parts.append(f'<path d="M{cx-17:.0f} {base:.0f} L{cx-17:.0f} {base-52:.0f} '
                     f'A17 22 0 0 1 {cx+17:.0f} {base-52:.0f} L{cx+17:.0f} {base:.0f} Z" fill="{window}" fill-opacity=".82"/>')
    else:  # jiangnan: bridge + waterside tower
        w = h * 0.34
        parts.append(_building(rng, cx - w / 2, base, w, h, fill, roof, edge, theme, 1.0, "eave"))
        bw = h * 1.15
        parts.append(
            f'<path d="M{cx-bw/2:.0f} {base:.0f} Q{cx:.0f} {base-h*0.30:.0f} {cx+bw/2:.0f} {base:.0f}" '
            f'fill="none" stroke="{_mix(fill, edge, .18)}" stroke-width="9"/>'
            f'<path d="M{cx-bw/2:.0f} {base-8:.0f} Q{cx:.0f} {base-h*0.30-8:.0f} {cx+bw/2:.0f} {base-8:.0f}" '
            f'fill="none" stroke="{edge}" stroke-width="2" stroke-opacity=".75"/>')
        for k in range(9):
            t = k / 8
            bx = cx - bw / 2 + bw * t
            by = base - h * 0.30 * (1 - (2 * t - 1) ** 2) - 14
            parts.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="3.4" fill="{window}"/>')
    return "".join(parts)


def _scene(seed: int, district_key: str, season_key: str, weather_key: str,
           palette: list[dict] | None, w: float, h: float, prefix: str,
           title: str = "", eyebrow: str = "", subtitle: str = "",
           title_mode: str = "skyline") -> str:
    """Render the layered city scene as SVG inner content (no outer <svg>)."""
    rng = _rng(seed, f"visual-v2:{district_key}")
    theme = _theme(district_key, weather_key, palette)
    portrait = h > w * 1.15
    horizon = h * (0.74 if portrait else 0.79)
    u = min(w, h) / 900  # design unit
    parts: list[str] = []
    parts.append(
        f'<defs>'
        f'<linearGradient id="{prefix}-sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{theme["top"]}"/>'
        f'<stop offset=".52" stop-color="{theme["mid"]}"/>'
        f'<stop offset=".82" stop-color="{_mix(theme["mid"], theme["horizon"], .72)}"/>'
        f'<stop offset="1" stop-color="{theme["horizon"]}"/></linearGradient>'
        f'<linearGradient id="{prefix}-water" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{_mix(theme["horizon"], theme["ink"], .68)}"/>'
        f'<stop offset="1" stop-color="{theme["ink"]}"/></linearGradient>'
        f'<radialGradient id="{prefix}-vignette" cx=".5" cy=".42" r=".85">'
        f'<stop offset=".62" stop-color="#000" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000" stop-opacity=".34"/></radialGradient>'
        f'<filter id="{prefix}-soft" x="-40%" y="-40%" width="180%" height="180%">'
        f'<feGaussianBlur stdDeviation="{max(4, 14*u):.0f}"/></filter>'
        f'<filter id="{prefix}-refl" x="-5%" y="-5%" width="110%" height="110%">'
        f'<feGaussianBlur stdDeviation="{max(1.2, 2.4*u):.1f}"/></filter>'
        f'<clipPath id="{prefix}-waterclip"><rect x="0" y="{horizon:.0f}" width="{w:.0f}" height="{h-horizon:.0f}"/></clipPath>'
        f'</defs>'
        f'<rect width="{w:.0f}" height="{h:.0f}" fill="url(#{prefix}-sky)"/>'
    )
    # Stars / distant particles, kept sparse and away from the title block.
    star_n = 0 if weather_key in ("rain", "fog") else int(70 * w * h / 1_440_000) + 18
    for _ in range(star_n):
        sx, sy = rng.uniform(0, w), rng.uniform(0, horizon * 0.62)
        if sx < w * 0.42 and sy < h * 0.24:
            continue
        parts.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{rng.uniform(.8,2.0):.1f}" '
                     f'fill="#fff" fill-opacity="{rng.uniform(.18,.75):.2f}"/>')
    # Moon / low sun with halo rings (right-hand negative space).
    mx, my = w * (0.80 if not portrait else 0.76), h * 0.20
    mr = min(w, h) * 0.062
    parts.append(
        f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{mr*2.1:.0f}" fill="{theme["moon"]}" fill-opacity=".045"/>'
        f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{mr*1.45:.0f}" fill="{theme["moon"]}" fill-opacity=".07"/>'
        f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{mr:.0f}" fill="{theme["moon"]}" fill-opacity=".94"/>'
        f'<circle cx="{mx-mr*.28:.0f}" cy="{my-mr*.18:.0f}" r="{mr*.13:.0f}" fill="{theme["horizon"]}" fill-opacity=".28"/>'
        f'<ellipse cx="{mx:.0f}" cy="{my:.0f}" rx="{mr*2.15:.0f}" ry="{mr*.52:.0f}" fill="none" '
        f'stroke="{theme["secondary"]}" stroke-width="1.3" stroke-dasharray="2 8" stroke-opacity=".55" '
        f'transform="rotate(-14 {mx:.0f} {my:.0f})"/>'
    )
    # Elongated clouds.
    for _ in range(6):
        cx, cy = rng.uniform(0, w), rng.uniform(h * 0.10, horizon * 0.55)
        cw = rng.uniform(w * 0.14, w * 0.34)
        parts.append(
            f'<g fill="{theme["mist"]}" fill-opacity="{rng.uniform(.05,.13):.2f}" filter="url(#{prefix}-soft)">'
            f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{cw/2:.0f}" ry="{max(7,18*u):.0f}"/>'
            f'<ellipse cx="{cx+cw*.22:.0f}" cy="{cy-10*u:.0f}" rx="{cw/3.4:.0f}" ry="{max(6,14*u):.0f}"/></g>')
    # Layered mountain ridges (atmospheric perspective).
    for i, (amp, t) in enumerate([(0.30, 0.30), (0.22, 0.52), (0.15, 0.74)]):
        fill = _mix(theme["horizon"], theme["ink"], t)
        parts.append(f'<path d="{_ridge(rng, w, horizon + 2, h * amp)}" fill="{fill}" '
                     f'fill-opacity="{0.38 + i * 0.20:.2f}"/>')
    # Holographic contour arcs behind the landmark.
    lcx = w * (0.50 if portrait else 0.585)
    for i in range(3):
        r = h * (0.30 + i * 0.085)
        parts.append(
            f'<path d="M{lcx-r:.0f} {horizon:.0f} A{r:.0f} {r:.0f} 0 0 1 {lcx+r:.0f} {horizon:.0f}" '
            f'fill="none" stroke="{theme["secondary"]}" stroke-width="1.2" '
            f'stroke-dasharray="{2+i*3} {7+i*2}" stroke-opacity="{.34-i*.08:.2f}"/>')
    # Small flying craft with trails.
    for _ in range(3):
        fx, fy = rng.uniform(w * .45, w * .92), rng.uniform(h * .16, h * .38)
        s = rng.uniform(6, 10) * max(u, .55)
        parts.append(
            f'<path d="M{fx-s*2.6:.0f} {fy+s*.35:.0f} L{fx-s:.0f} {fy:.0f}" stroke="{theme["secondary"]}" '
            f'stroke-width="1.4" stroke-opacity=".45"/>'
            f'<path d="M{fx-s:.0f} {fy:.0f} L{fx+s:.0f} {fy-s*.28:.0f} L{fx+s*.45:.0f} {fy+s*.30:.0f} Z" '
            f'fill="{theme["paper"]}" fill-opacity=".88"/>'
            f'<circle cx="{fx+s*.35:.0f}" cy="{fy:.0f}" r="{max(1.6,s*.14):.1f}" fill="{theme["accent"]}"/>')

    city: list[str] = []
    # Far skyline: quiet silhouettes.
    x = -w * 0.02
    while x < w:
        bw = rng.uniform(w * .035, w * .075)
        bh = rng.uniform(h * .10, h * .30)
        city.append(_building(rng, x, horizon, bw, bh, theme["far"],
                              _mix(theme["far"], theme["ink"], .25), theme["secondary"],
                              theme, detail=0.22))
        x += bw + rng.uniform(2, w * .012)
    # Mid layer with gaps so the skyline can breathe.
    slots = 9 if not portrait else 7
    for i in range(slots):
        cx = w * (i + 0.5) / slots + rng.uniform(-w*.018, w*.018)
        if abs(cx - lcx) < w * 0.115:
            continue
        bw = rng.uniform(w * .055, w * .095) * (1.25 if portrait else 1)
        bh = rng.uniform(h * .20, h * .43) * (0.9 if portrait else 1)
        city.append(_building(rng, cx - bw / 2, horizon, bw, bh, theme["mid_building"],
                              _mix(theme["roof"], theme["mid"], .35), theme["secondary"],
                              theme, detail=0.65))
    # Mist band between mid and foreground.
    city.append(f'<ellipse cx="{w/2:.0f}" cy="{horizon-h*.035:.0f}" rx="{w*.56:.0f}" ry="{h*.045:.0f}" '
                f'fill="{theme["mist"]}" fill-opacity="{.16 if weather_key in ("fog","rain") else .09}" '
                f'filter="url(#{prefix}-soft)"/>')
    # Foreground flank buildings (fewer, larger, varied).
    flank = [0.055, 0.155, 0.255, 0.365, 0.735, 0.835, 0.935] if not portrait else [0.10, 0.24, 0.76, 0.90]
    height_pattern = [0.30, 0.42, 0.26, 0.44, 0.38, 0.46, 0.31] if not portrait else [0.34, 0.26, 0.30, 0.40]
    for idx, fx in enumerate(flank):
        bw = rng.uniform(w * .062, w * .105) * (1.35 if portrait else 1)
        bh = h * height_pattern[idx % len(height_pattern)] * rng.uniform(.92, 1.08)
        roof_c = _mix(theme["roof"], theme["secondary"], rng.uniform(0, .45))
        city.append(_building(rng, w * fx - bw / 2, horizon, bw, bh, theme["fg_building"],
                              roof_c, theme["secondary"], theme, detail=1.0))
    # Focal landmark last so it owns the composition.
    city.append(_landmark(rng, district_key, lcx, horizon, h * (0.56 if not portrait else 0.44), theme))
    city_svg = f'<g id="{prefix}-city">' + "".join(city) + "</g>"
    parts.append(city_svg)
    # Water + reflection + shimmer.
    parts.append(f'<rect x="0" y="{horizon:.0f}" width="{w:.0f}" height="{h-horizon:.0f}" fill="url(#{prefix}-water)"/>')
    parts.append(
        f'<g clip-path="url(#{prefix}-waterclip)" opacity=".42" '
        f'transform="translate(0 {horizon*1.30:.0f}) scale(1 -0.30)">{city_svg.replace(f' id="{prefix}-city"', "")}</g>')
    for _ in range(46):
        sx = rng.uniform(0, w)
        sy = rng.uniform(horizon + 8, h - 12)
        ln = rng.uniform(14, 74) * (0.55 + (sy - horizon) / max(1, h - horizon))
        color = theme["window"] if rng.random() > .35 else theme["secondary"]
        parts.append(f'<line x1="{sx:.0f}" y1="{sy:.0f}" x2="{sx+ln:.0f}" y2="{sy:.0f}" '
                     f'stroke="{color}" stroke-width="{rng.uniform(1,2.4):.1f}" '
                     f'stroke-opacity="{rng.uniform(.10,.42):.2f}" stroke-linecap="round"/>')
    for _ in range(30):
        sx = rng.uniform(w * .03, w * .97)
        sy = horizon + rng.uniform(5, (h - horizon) * .35)
        ln = rng.uniform((h - horizon) * .12, (h - horizon) * .38)
        color = theme["window"] if rng.random() > .3 else theme["accent"]
        parts.append(f'<line x1="{sx:.0f}" y1="{sy:.0f}" x2="{sx+rng.uniform(-4,4):.0f}" y2="{min(h-8,sy+ln):.0f}" '
                     f'stroke="{color}" stroke-width="{rng.uniform(1.6,3):.1f}" stroke-linecap="round" '
                     f'stroke-opacity="{rng.uniform(.05,.15):.2f}"/>')
    parts.append(f'<line x1="0" y1="{horizon:.0f}" x2="{w:.0f}" y2="{horizon:.0f}" '
                 f'stroke="{theme["secondary"]}" stroke-width="1.6" stroke-opacity=".5"/>')
    # Foreground shore, reeds and lanterns frame the bottom corners.
    parts.append(f'<path d="M0 {h:.0f} L0 {h*.965:.0f} Q{w*.20:.0f} {h*.925:.0f} {w*.42:.0f} {h*.972:.0f} '
                 f'T{w:.0f} {h*.955:.0f} L{w:.0f} {h:.0f} Z" fill="{theme["ink"]}" fill-opacity=".88"/>')
    for lx in (w * .045, w * .955):
        ly = h * .925
        parts.append(f'<line x1="{lx:.0f}" y1="{h:.0f}" x2="{lx:.0f}" y2="{ly:.0f}" stroke="{theme["ink"]}" stroke-width="4"/>'
                     f'<circle cx="{lx:.0f}" cy="{ly-8:.0f}" r="{max(5,9*u):.0f}" fill="{theme["accent"]}" fill-opacity=".92"/>'
                     f'<circle cx="{lx:.0f}" cy="{ly-8:.0f}" r="{max(9,15*u):.0f}" fill="{theme["window"]}" fill-opacity=".10"/>')
    for _ in range(26):
        rx = rng.choice([rng.uniform(0, w*.16), rng.uniform(w*.84, w)])
        rh = rng.uniform(h*.035, h*.085)
        parts.append(f'<path d="M{rx:.0f} {h:.0f} Q{rx+rng.uniform(-9,9):.0f} {h-rh*.6:.0f} '
                     f'{rx+rng.uniform(-14,14):.0f} {h-rh:.0f}" fill="none" stroke="{theme["ink"]}" '
                     f'stroke-width="2.2" stroke-opacity=".8"/>')
    # Weather particles, restrained.
    if weather_key == "rain":
        for _ in range(70):
            px, py = rng.uniform(0, w), rng.uniform(0, horizon)
            ln = rng.uniform(14, 30)
            parts.append(f'<line x1="{px:.0f}" y1="{py:.0f}" x2="{px-ln*.22:.0f}" y2="{py+ln:.0f}" '
                         f'stroke="#cfe3ea" stroke-width="1.1" stroke-opacity="{rng.uniform(.10,.30):.2f}"/>')
    elif weather_key == "snow":
        for _ in range(80):
            parts.append(f'<circle cx="{rng.uniform(0,w):.0f}" cy="{rng.uniform(0,horizon):.0f}" '
                         f'r="{rng.uniform(1.2,3.2):.1f}" fill="#fff" fill-opacity="{rng.uniform(.25,.8):.2f}"/>')
    elif season_key == "autumn":
        for _ in range(34):
            px, py = rng.uniform(0, w), rng.uniform(h*.25, horizon)
            parts.append(f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="4.5" ry="2.2" '
                         f'transform="rotate({rng.randint(-50,50)} {px:.0f} {py:.0f})" '
                         f'fill="#e8b45a" fill-opacity="{rng.uniform(.25,.65):.2f}"/>')
    elif season_key == "spring":
        for _ in range(34):
            px, py = rng.uniform(0, w), rng.uniform(h*.22, horizon)
            parts.append(f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="4.2" ry="2.4" '
                         f'transform="rotate({rng.randint(-50,50)} {px:.0f} {py:.0f})" '
                         f'fill="#f2c4ce" fill-opacity="{rng.uniform(.22,.6):.2f}"/>')

    # Typography in the sky's negative space.
    if title_mode in ("skyline", "panel") and title:
        tx = w * 0.055
        scale = 1.0 if title_mode == "skyline" else 0.62
        title_size = max(26, min(74, w * 0.046)) * scale
        parts.append(
            f'<rect x="{tx:.0f}" y="{h*.072:.0f}" width="{max(3,5*u):.0f}" height="{title_size*1.55:.0f}" fill="{theme["accent"]}"/>'
            f'<text x="{tx+22*u+8:.0f}" y="{h*.072+title_size*.92:.0f}" fill="{theme["paper"]}" '
            f'font-size="{title_size:.0f}" font-family="{SERIF}" font-weight="700" letter-spacing="3">'
            f'{html.escape(title)}</text>')
        if eyebrow:
            parts.append(
                f'<text x="{tx+24*u+8:.0f}" y="{h*.072+title_size*1.72:.0f}" fill="{theme["secondary"]}" '
                f'font-size="{max(11,title_size*.30):.0f}" font-family="{SANS}" letter-spacing="4">'
                f'{html.escape(eyebrow.upper())}</text>')
        if subtitle and title_mode == "skyline":
            parts.append(
                f'<text x="{tx+24*u+8:.0f}" y="{h*.072+title_size*2.18:.0f}" fill="#d7dee6" fill-opacity=".82" '
                f'font-size="{max(13,title_size*.34):.0f}" font-family="{SANS}" letter-spacing="1.5">'
                f'{html.escape(subtitle)}</text>')
    parts.append(f'<rect width="{w:.0f}" height="{h:.0f}" fill="url(#{prefix}-vignette)"/>')
    return "".join(parts)


def make_svg(seed: int, district_key: str, season_key: str, weather_key: str,
             palette: list[dict] | None = None, name: str = "", motto: str = "",
             meta: str = "") -> str:
    """1600x900 layered skyline (1.1.0 visual system)."""
    info = DISTRICTS[district_key]
    season_name, _motif = SEASONS[season_key]
    subtitle = meta or f"{season_name} · {WEATHERS[weather_key]}"
    scene = _scene(seed, district_key, season_key, weather_key, palette,
                   1600, 900, "sky", title=name or info["title"],
                   eyebrow=info["title_en"], subtitle=motto or subtitle)
    label = html.escape(f"{name or info['title']}天际线")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1600" height="900" '
            f'viewBox="0 0 1600 900" role="img" aria-label="{label}">{scene}</svg>')


POSTER_FORMATS = {
    "landscape": (1920, 1080, "横版海报 16:9"),
    "portrait": (1080, 1920, "竖版壁纸 9:16"),
    "square": (1440, 1440, "方形分享图 1:1"),
}


def make_poster_svg(pack: "CityPack", poster_format: str = "landscape") -> str:
    """Poster / wallpaper / social-share SVG with editorial typography."""
    if poster_format not in POSTER_FORMATS:
        raise ValueError(f"unknown poster format: {poster_format}")
    w, h, _label = POSTER_FORMATS[poster_format]
    theme = _theme(pack.district_key, pack.weather_key, pack.palette)
    scene = _scene(pack.seed, pack.district_key, pack.season_key, pack.weather_key,
                   pack.palette, w, h, "poster", title_mode="none")
    portrait = poster_format == "portrait"
    tx = w * 0.07
    title_size = w * (0.105 if portrait else 0.058)
    base_y = h * (0.845 if portrait else 0.795)
    # Soft scrim behind the title block for legibility.
    scrim_h = h * (0.30 if portrait else 0.34)
    overlay = [
        f'<defs><linearGradient id="poster-scrim" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#05080f" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#05080f" stop-opacity=".78"/></linearGradient></defs>',
        f'<rect x="0" y="{h-scrim_h:.0f}" width="{w}" height="{scrim_h:.0f}" fill="url(#poster-scrim)"/>',
        f'<rect x="{w*.028:.0f}" y="{h*.028:.0f}" width="{w*.944:.0f}" height="{h*.944:.0f}" fill="none" '
        f'stroke="{theme["paper"]}" stroke-opacity=".34" stroke-width="2"/>',
        f'<rect x="{w*.036:.0f}" y="{h*.036:.0f}" width="{w*.928:.0f}" height="{h*.928:.0f}" fill="none" '
        f'stroke="{theme["accent"]}" stroke-opacity=".45" stroke-width="1"/>',
        f'<text x="{tx:.0f}" y="{base_y-title_size*1.42:.0f}" fill="{theme["secondary"]}" '
        f'font-size="{max(17,w*.016):.0f}" font-family="{SANS}" letter-spacing="6">'
        f'{html.escape(DISTRICTS[pack.district_key]["title_en"].upper())} · {html.escape(pack.solar_term.get("name",""))}</text>',
        f'<text x="{tx:.0f}" y="{base_y:.0f}" fill="{theme["paper"]}" font-size="{title_size:.0f}" '
        f'font-family="{SERIF}" font-weight="700" letter-spacing="6">{html.escape(pack.name)}</text>',
        f'<rect x="{tx+2:.0f}" y="{base_y+title_size*.28:.0f}" width="{w*.16:.0f}" height="4" fill="{theme["accent"]}"/>',
        f'<text x="{tx:.0f}" y="{base_y+title_size*.72:.0f}" fill="#e6ddcb" fill-opacity=".92" '
        f'font-size="{max(20,title_size*.34):.0f}" font-family="{SERIF}" letter-spacing="3">'
        f'{html.escape(pack.motto)}</text>',
        f'<text x="{tx:.0f}" y="{h*.945:.0f}" fill="#cbd5e1" fill-opacity=".78" '
        f'font-size="{max(15,w*.0135):.0f}" font-family="{SANS}" letter-spacing="2">'
        f'{html.escape(pack.district)} · {html.escape(pack.season)} · {html.escape(pack.weather)} · SEED {pack.seed}</text>',
    ]
    # Traditional-color strip, bottom right.
    strip_w = w * (0.34 if portrait else 0.24)
    sx = w - tx - strip_w
    sy = h * 0.928
    seg = strip_w / max(1, len(pack.palette))
    for i, color in enumerate(pack.palette):
        overlay.append(f'<rect x="{sx+i*seg:.0f}" y="{sy:.0f}" width="{seg-3:.0f}" height="{max(8,h*.010):.0f}" '
                       f'rx="3" fill="{_mix(color["hex"], "#0a101d", .28)}"/>')
    # Vertical district title on the right edge (editorial accent).
    vx = w * 0.945
    vy = h * 0.16
    for i, ch in enumerate(pack.district):
        overlay.append(f'<text x="{vx:.0f}" y="{vy+i*max(30,w*.030):.0f}" text-anchor="middle" '
                       f'fill="{theme["paper"]}" fill-opacity=".82" font-size="{max(24,w*.024):.0f}" '
                       f'font-family="{SERIF}" font-weight="700">{html.escape(ch)}</text>')
    label = html.escape(f"{pack.name}海报")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
            + scene + "".join(overlay) + "</svg>")


def make_gallery_svg(packs: list["CityPack"] | None = None, seed: int = 20261221) -> str:
    """Six-city contact-sheet gallery (1800x1240)."""
    if packs is None:
        presets = [
            ("changan", "autumn", "sunset"), ("jiangnan", "spring", "rain"),
            ("dunhuang", "summer", "clear"), ("shanhai", "winter", "snow"),
            ("luoyang", "spring", "sunset"), ("chengdu", "autumn", "fog"),
        ]
        packs = [build_city(DISTRICTS[d]["title"], d, seed + i, season, weather)
                 for i, (d, season, weather) in enumerate(presets)]
    w, h = 1800, 1240
    margin, gap, header = 56, 26, 150
    panel_w = (w - margin * 2 - gap * 2) / 3
    panel_h = (h - header - margin - gap) / 2
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="东方赛博六城画廊">',
        f'<rect width="{w}" height="{h}" fill="#0a101d"/>',
        f'<text x="{margin}" y="78" fill="#f3ead8" font-size="52" font-family="{SERIF}" '
        f'font-weight="700" letter-spacing="5">东方赛博 · 六城画廊</text>',
        f'<text x="{margin+3}" y="116" fill="#9fb3c4" font-size="21" font-family="{SANS}" letter-spacing="4">'
        f'ORIENTAL CYBER CITIES · 同一种子，六种东方未来</text>',
    ]
    for i, pack in enumerate(packs[:6]):
        col, row = i % 3, i // 3
        px = margin + col * (panel_w + gap)
        py = header + row * (panel_h + gap)
        scene = _scene(pack.seed, pack.district_key, pack.season_key, pack.weather_key,
                       pack.palette, panel_w, panel_h, f"gal{i}",
                       title=pack.district, eyebrow=DISTRICTS[pack.district_key]["title_en"],
                       title_mode="panel")
        parts.append(
            f'<defs><clipPath id="galclip{i}"><rect x="{px:.0f}" y="{py:.0f}" '
            f'width="{panel_w:.0f}" height="{panel_h:.0f}" rx="20"/></clipPath></defs>'
            f'<g clip-path="url(#galclip{i})"><g transform="translate({px:.0f} {py:.0f})">{scene}</g></g>'
            f'<rect x="{px:.0f}" y="{py:.0f}" width="{panel_w:.0f}" height="{panel_h:.0f}" rx="20" '
            f'fill="none" stroke="#ffffff" stroke-opacity=".16" stroke-width="1.5"/>')
    parts.append("</svg>")
    return "".join(parts)


def render_gallery_html(packs: list["CityPack"]) -> str:
    e = html.escape
    cards = "".join(
        f'<article class="card"><div class="art">{pack.svg}</div>'
        f'<h2>{e(pack.district)}</h2><p class="motto">{e(pack.motto)}</p>'
        f'<p>{e(pack.solar_term.get("name",""))} · {e(pack.season)} · {e(pack.weather)} · 种子 {pack.seed}</p>'
        f'<p>{"".join(f"<span class=chip style=background:{c["hex"]}></span>" for c in pack.palette)}</p></article>'
        for pack in packs)
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>东方赛博 · 六城画廊</title><style>
body{{margin:0;background:#0a101d;color:#e8e2d4;font-family:{SANS}}}
main{{max-width:1280px;margin:auto;padding:36px 22px 56px}}h1{{font-family:{SERIF};letter-spacing:.12em;font-size:clamp(30px,5vw,52px);margin:0}}
.sub{{color:#9fb3c4;letter-spacing:.28em}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:22px;margin-top:28px}}
.card{{background:#111a2c;border:1px solid #ffffff22;border-radius:20px;padding:14px;overflow:hidden}}
.art svg{{width:100%;height:auto;border-radius:14px;display:block}}h2{{font-family:{SERIF};letter-spacing:.08em}}
.motto{{color:#e8cf9f}}.chip{{display:inline-block;width:26px;height:12px;border-radius:4px;margin-right:5px}}
</style></head><body><main><h1>东方赛博 · 六城画廊</h1><p class="sub">ORIENTAL CYBER CITIES</p>
<div class="grid">{cards}</div></main></body></html>"""


def make_map_svg(name: str, district_key: str, neighborhoods: list[dict], seed: int) -> str:
    """Stylized cartographic district map: muted fills, river, roads, legend."""
    rng = _rng(seed, f"map-v2:{district_key}")
    info = DISTRICTS[district_key]
    w, h = 1600, 1100
    mx, my, mw, mh = 64, 168, 1112, 852
    gap = 16
    cell_w = (mw - gap * 2) / 3
    cell_h = (mh - gap * 2) / 3
    accent, secondary = _DISTRICT_ACCENT[district_key]
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{html.escape(name)}街区地图">',
        f'<defs><linearGradient id="map-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#0c1424"/><stop offset="1" stop-color="#101c2e"/></linearGradient>'
        f'<clipPath id="map-clip"><rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="26"/></clipPath></defs>',
        f'<rect width="{w}" height="{h}" fill="url(#map-bg)"/>',
        f'<rect x="26" y="26" width="{w-52}" height="{h-52}" rx="30" fill="none" stroke="#f3ead8" stroke-opacity=".20"/>',
        f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="26" fill="#0e1828"/>',
    ]
    # Faint contour arcs + dot grid inside the map frame.
    inner = []
    for i in range(7):
        r = 180 + i * 130
        inner.append(f'<circle cx="{mx+mw*.82:.0f}" cy="{my+mh*.16:.0f}" r="{r}" fill="none" '
                     f'stroke="#8fb6c4" stroke-opacity=".07" stroke-width="1.4"/>')
    for gx in range(int(mx + 36), int(mx + mw - 20), 52):
        for gy in range(int(my + 36), int(my + mh - 20), 52):
            inner.append(f'<circle cx="{gx}" cy="{gy}" r="1.6" fill="#cbd5e1" fill-opacity=".10"/>')
    # Neighborhood cells with inner blocks, streets and parks.
    for hood in neighborhoods:
        row, col = hood["grid"]["row"], hood["grid"]["col"]
        x = mx + col * (cell_w + gap)
        y = my + row * (cell_h + gap)
        base_color = hood["color"]
        fill = _mix(base_color, "#0e1828", 0.82)
        stroke = _mix(base_color, "#0e1828", 0.48)
        inner.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{cell_w:.0f}" height="{cell_h:.0f}" rx="22" '
                     f'fill="{fill}" stroke="{stroke}" stroke-opacity=".75" stroke-width="1.6"/>')
        # city blocks
        for _ in range(16):
            bx = rng.uniform(x + 18, x + cell_w - 62)
            by = rng.uniform(y + cell_h * .48, y + cell_h - 42)
            bw2, bh2 = rng.uniform(20, 48), rng.uniform(12, 30)
            inner.append(f'<rect x="{bx:.0f}" y="{by:.0f}" width="{bw2:.0f}" height="{bh2:.0f}" rx="4" '
                         f'fill="#ffffff" fill-opacity="{rng.uniform(.035,.09):.3f}"/>')
        # streets
        for t in (0.36, 0.58, 0.80):
            inner.append(f'<line x1="{x+14:.0f}" y1="{y+cell_h*t:.0f}" x2="{x+cell_w-14:.0f}" y2="{y+cell_h*t+rng.uniform(-8,8):.0f}" '
                         f'stroke="#e8e2d4" stroke-opacity=".10" stroke-width="5"/>')
            inner.append(f'<line x1="{x+cell_w*t:.0f}" y1="{y+14:.0f}" x2="{x+cell_w*t+rng.uniform(-8,8):.0f}" y2="{y+cell_h-14:.0f}" '
                         f'stroke="#e8e2d4" stroke-opacity=".08" stroke-width="5"/>')
        # park
        px, py = x + cell_w * rng.uniform(.68, .86), y + cell_h * rng.uniform(.62, .84)
        inner.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{rng.uniform(17,27):.0f}" fill="#6f9a6a" fill-opacity=".30"/>'
                     f'<circle cx="{px:.0f}" cy="{py:.0f}" r="4" fill="#a8c69a" fill-opacity=".8"/>')
        # labels (kept in the calm upper area of each cell)
        inner.append(
            f'<circle cx="{x+30:.0f}" cy="{y+40:.0f}" r="7" fill="{_mix(base_color, "#f3ead8", .25)}"/>'
            f'<text x="{x+48:.0f}" y="{y+50:.0f}" fill="#f3ead8" font-size="31" font-family="{SERIF}" '
            f'font-weight="700" letter-spacing="2">{html.escape(hood["name"])}</text>'
            f'<text x="{x+48:.0f}" y="{y+82:.0f}" fill="#b9c6d4" font-size="19" font-family="{SANS}">'
            f'{html.escape(hood["function"])} · {hood["population_wan"]} 万人</text>'
            f'<text x="{x+48:.0f}" y="{y+112:.0f}" fill="#8fa3b8" font-size="17" font-family="{SANS}">'
            f'{html.escape(" / ".join(hood["buildings"]))}</text>')
    # River over the lower third, with bridges; labels stay clear above it.
    river_y = my + mh * 0.855
    inner.append(
        f'<path d="M{mx-10} {river_y+54:.0f} C {mx+mw*.28:.0f} {river_y-58:.0f}, {mx+mw*.55:.0f} {river_y+72:.0f}, '
        f'{mx+mw+10} {river_y-34:.0f}" fill="none" stroke="#5fa8bd" stroke-width="30" stroke-opacity=".30" stroke-linecap="round"/>'
        f'<path d="M{mx-10} {river_y+54:.0f} C {mx+mw*.28:.0f} {river_y-58:.0f}, {mx+mw*.55:.0f} {river_y+72:.0f}, '
        f'{mx+mw+10} {river_y-34:.0f}" fill="none" stroke="#9fd3de" stroke-width="3" stroke-opacity=".65" stroke-linecap="round"/>')
    for bx, by, rot in [(mx + mw * .30, river_y + 6, -18), (mx + mw * .63, river_y + 38, 14), (mx + mw * .88, river_y - 18, -10)]:
        inner.append(f'<rect x="{bx-34:.0f}" y="{by-7:.0f}" width="68" height="14" rx="7" '
                     f'transform="rotate({rot} {bx:.0f} {by:.0f})" fill="#e8cf9f" fill-opacity=".9"/>')
    # Ring road + avenues.
    inner.append(f'<rect x="{mx+22}" y="{my+22}" width="{mw-44}" height="{mh-44}" rx="24" fill="none" '
                 f'stroke="#e8cf9f" stroke-width="2.4" stroke-dasharray="12 9" stroke-opacity=".42"/>')
    parts.append(f'<g clip-path="url(#map-clip)">' + "".join(inner) + "</g>")
    parts.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="26" fill="none" '
                 f'stroke="#f3ead8" stroke-opacity=".28" stroke-width="1.6"/>')
    # Title block.
    parts.append(
        f'<rect x="64" y="58" width="6" height="74" fill="{accent}"/>'
        f'<text x="92" y="104" fill="#f3ead8" font-size="46" font-family="{SERIF}" font-weight="700" letter-spacing="3">'
        f'{html.escape(name)} · {html.escape(info["title"])}街区地图</text>'
        f'<text x="94" y="140" fill="#9fb3c4" font-size="20" font-family="{SANS}" letter-spacing="2">'
        f'{html.escape(info["motto"])} · 九坊 · 同一种子生成同一张地图</text>')
    # Legend / compass / scale panel.
    lx, ly, lw = 1224, 168, 312
    parts.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="852" rx="24" fill="#111c30" '
                 f'stroke="#ffffff" stroke-opacity=".14"/>')
    parts.append(f'<text x="{lx+28}" y="{ly+52}" fill="#f3ead8" font-size="27" font-family="{SERIF}" '
                 f'font-weight="700" letter-spacing="3">图例</text>')
    for i, (func, _key, color) in enumerate(NEIGHBORHOOD_FUNCTIONS):
        yy = ly + 92 + i * 46
        parts.append(f'<rect x="{lx+28}" y="{yy-19}" width="24" height="24" rx="6" '
                     f'fill="{_mix(color, "#0e1828", .62)}" stroke="{_mix(color, "#f3ead8", .2)}"/>'
                     f'<text x="{lx+66}" y="{yy}" fill="#d7dee6" font-size="21" font-family="{SANS}">{func}</text>')
    cy = ly + 92 + 9 * 46 + 58
    parts.append(
        f'<line x1="{lx+28}" y1="{cy-34}" x2="{lx+lw-28}" y2="{cy-34}" stroke="#ffffff" stroke-opacity=".14"/>'
        f'<g transform="translate({lx+62} {cy+38})"><circle r="38" fill="none" stroke="#9fb3c4" stroke-opacity=".7"/>'
        f'<circle r="29" fill="none" stroke="#9fb3c4" stroke-opacity=".35"/>'
        f'<path d="M0 -31 L9 10 L0 2 L-9 10 Z" fill="{accent}"/>'
        f'<path d="M0 31 L7 -6 L0 0 L-7 -6 Z" fill="#9fb3c4" fill-opacity=".65"/>'
        f'<text y="-48" text-anchor="middle" fill="#f3ead8" font-size="21" font-family="{SERIF}" font-weight="700">北</text></g>'
        f'<text x="{lx+122}" y="{cy+30}" fill="#d7dee6" font-size="20" font-family="{SANS}">河流 / 桥梁</text>'
        f'<path d="M{lx+122} {cy+52} Q{lx+180} {cy+36} {lx+lw-34} {cy+54}" fill="none" stroke="#9fd3de" stroke-width="5" stroke-opacity=".7"/>'
        f'<rect x="{lx+176}" y="{cy+43}" width="42" height="9" rx="4" fill="#e8cf9f"/>'
        f'<g transform="translate({lx+28} {cy+118})">'
        f'<rect width="72" height="9" fill="#f3ead8"/><rect x="72" width="72" height="9" fill="#54677c"/>'
        f'<rect x="144" width="72" height="9" fill="#f3ead8"/>'
        f'<text y="34" fill="#9fb3c4" font-size="16" font-family="{SANS}">0</text>'
        f'<text x="62" y="34" fill="#9fb3c4" font-size="16" font-family="{SANS}">1</text>'
        f'<text x="134" y="34" fill="#9fb3c4" font-size="16" font-family="{SANS}">2</text>'
        f'<text x="206" y="34" fill="#9fb3c4" font-size="16" font-family="{SANS}">3 公里</text></g>'
        f'<text x="{lx+28}" y="{ly+812}" fill="#71879c" font-size="16" font-family="{SANS}">虚构城市示意图 · 非真实地理数据</text>')
    parts.append("</svg>")
    return "".join(parts)

# ---------------------------------------------------------------------------
# City assembly
# ---------------------------------------------------------------------------

def build_city(
    name: str,
    district_key: str,
    seed: int,
    season_key: str = "spring",
    weather_key: str = "rain",
    solar_term_key: str | None = None,
    npc_count: int = 5,
    duration: int = 10,
    ratio: str = "16:9",
) -> CityPack:
    if district_key not in DISTRICTS:
        raise ValueError(f"unknown district: {district_key}")
    if season_key not in SEASONS:
        raise ValueError(f"unknown season: {season_key}")
    if weather_key not in WEATHERS:
        raise ValueError(f"unknown weather: {weather_key}")
    if ratio not in ("16:9", "9:16", "1:1", "21:9"):
        raise ValueError(f"unknown ratio: {ratio}")
    if not name.strip():
        raise ValueError("name must not be empty")

    info = DISTRICTS[district_key]
    term = get_solar_term(solar_term_key, season_key, seed)
    # An explicitly chosen solar term defines the season for coherence.
    if solar_term_key:
        season_key = term[2]
    season_name, season_motif = SEASONS[season_key]
    weather = WEATHERS[weather_key]

    palette = build_palette(district_key, seed)
    neighborhoods = build_neighborhoods(district_key, seed)
    buildings = build_buildings(district_key, neighborhoods, seed)
    npcs = build_npcs(neighborhoods, seed, npc_count)
    festivals = build_festivals(district_key, term, seed)
    economy = build_economy(district_key, neighborhoods, seed)
    storyline = build_storyline(name, district_key, npcs, term, festivals)
    storyboard = build_storyboard(name, district_key, npcs, term, weather, duration, ratio)

    hero = npcs[0]
    resident = f"{hero['name']}（{hero['occupation']}）"
    story_hook = (
        f"{term[1]}之夜，{resident}在{info['landmarks'][0]}发现一段被城市遗忘的记忆，"
        f"决定乘{info['transport'][0]}穿越整座{info['title']}把它送回主人身边。"
    )
    palette_text = "、".join(f"{p['name']}({p['hex']})" for p in palette[:5])
    image_prompt = (
        f"{ratio} 电影概念图，{name}，{info['title']}，{term[1]}时节，{weather}。"
        f"城市融合{info['motifs']}，季节元素为{season_motif}，物候：{term[4]}。"
        f"传统色板：{palette_text}。"
        f"地标包括{'、'.join(info['landmarks'])}，交通包括{'、'.join(info['transport'])}。"
        "榫卯结构与未来材料结合，青铜纹样成为建筑发光线路，全息山水漂浮在楼宇之间。"
        "前景有行人与小型飞行器，中景是层叠塔楼，远景是云雾山峦，"
        "真实材质、清晰空间层次、无文字、无水印。"
    )
    image_prompt_en = (
        f"{ratio} cinematic concept art, {name}, {info['title_en']}, solar term {term[1]}, "
        f"featuring {info['motifs_en']}, traditional Chinese color palette "
        f"({', '.join(p['pinyin'] + ' ' + p['hex'] for p in palette[:5])}), "
        "mortise-and-tenon structures with future materials, bronze patterns as glowing "
        "circuit lines, holographic mountains between towers, layered depth, "
        "photorealistic materials, no text, no watermark."
    )
    video_prompt = (
        f"以概念图为首帧生成{duration}秒{ratio}连续镜头："
        + "；".join(f"{s['time']}{s['camera']}，{s['visual']}" for s in storyboard)
        + "。建筑结构、灯光方向和天气保持连续，不跳切，不突然变焦，不出现文字乱码。"
    )
    video_prompt_en = (
        f"Use the concept art as the first frame, {duration}s {ratio} continuous shot: "
        "low-altitude push through the streets, rise along mortise-and-tenon towers, "
        "holographic mountains unfold between buildings, pull back to the full skyline. "
        "Stable architecture and lighting, no jump cuts, no sudden zoom, no garbled text."
    )
    negative_prompt = (
        "建筑结构变形、屋檐粘连、文字乱码、水印、人物五官漂移、手指畸形、"
        "荧光过饱和、镜头瞬移、背景闪烁、过度锐化"
    )
    douyin_caption = (
        f"{name}｜如果中国古城长成了未来城市\n"
        f"{story_hook}\n"
        f"#{term[1]} #东方赛博 #中国文化 #国风 #AI视频 #未来城市"
    )
    return CityPack(
        name=name, district=info["title"], district_key=district_key,
        season=season_name, weather=weather, seed=seed,
        landmarks=list(info["landmarks"]), transport=list(info["transport"]),
        resident=resident, story_hook=story_hook,
        image_prompt=image_prompt, video_prompt=video_prompt,
        negative_prompt=negative_prompt, douyin_caption=douyin_caption,
        svg=make_svg(seed, district_key, season_key, weather_key, palette,
                     name=name, motto=info["motto"]),
        motto=info["motto"],
        solar_term={"key": term[0], "name": term[1], "season": term[2],
                    "date": term[3], "phenology": term[4], "city_event": term[5]},
        palette=palette, neighborhoods=neighborhoods, buildings=buildings,
        npcs=npcs, festivals=festivals, economy=economy,
        storyline=storyline, storyboard=storyboard,
        image_prompt_en=image_prompt_en, video_prompt_en=video_prompt_en,
        map_svg=make_map_svg(name, district_key, neighborhoods, seed),
        ratio=ratio, duration=duration,
        season_key=season_key, weather_key=weather_key,
    )


def validate_pack(pack: CityPack) -> list[str]:
    """Return a list of consistency issues; empty means valid."""
    issues: list[str] = []
    if sum(pack.economy.get("industries_share_percent", {}).values()) != 100:
        issues.append("industry shares do not sum to 100")
    if sum(pack.economy.get("energy_mix_percent", {}).values()) != 100:
        issues.append("energy mix does not sum to 100")
    if len(pack.neighborhoods) != 9:
        issues.append("expected 9 neighborhoods")
    if len({n["name"] for n in pack.neighborhoods}) != len(pack.neighborhoods):
        issues.append("duplicate neighborhood names")
    if len({n["name"] for n in pack.npcs}) != len(pack.npcs):
        issues.append("duplicate NPC names")
    if not pack.svg.startswith("<svg") or not pack.map_svg.startswith("<svg"):
        issues.append("svg output malformed")
    for color in pack.palette:
        if color["name"] not in COLOR_INDEX:
            issues.append(f"unknown palette color: {color['name']}")
    if pack.solar_term.get("key") not in SOLAR_TERM_INDEX:
        issues.append("unknown solar term in pack")
    if not pack.storyboard:
        issues.append("empty storyboard")
    if not make_poster_svg(pack).startswith("<svg"):
        issues.append("poster svg malformed")
    return issues


def pack_to_dict(pack: CityPack, include_svg: bool = False) -> dict:
    data = asdict(pack)
    if not include_svg:
        data.pop("svg", None)
        data.pop("map_svg", None)
    return data

# ---------------------------------------------------------------------------
# Renderers: Markdown / HTML / storyboard / calendar
# ---------------------------------------------------------------------------

def render_storyboard_markdown(pack: CityPack) -> str:
    lines = [f"# {pack.name} · {pack.duration}秒短视频分镜表", "",
             "| 镜头 | 时间 | 景别 | 运镜 | 画面 | 声音 |",
             "|---|---|---|---|---|---|"]
    for s in pack.storyboard:
        lines.append(f"| {s['shot']} | {s['time']} | {s['shot_type']} | {s['camera']} | {s['visual']} | {s['audio']} |")
    lines += ["", "## 逐镜头提示词", ""]
    for s in pack.storyboard:
        lines += [f"### 镜头{s['shot']}（{s['time']}）", f"- 中文：{s['prompt_zh']}", f"- English: {s['prompt_en']}", ""]
    lines += ["## 负面提示词", "", pack.negative_prompt, "", "## 发布文案", "", pack.douyin_caption, ""]
    return "\n".join(lines)


def render_storyboard_csv(pack: CityPack) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=["shot", "time", "shot_type", "camera", "visual", "audio", "prompt_zh", "prompt_en"])
    writer.writeheader()
    writer.writerows(pack.storyboard)
    return buf.getvalue()


def render_calendar_markdown(pack: CityPack) -> str:
    lines = [f"# {pack.name} · 节气与节日日历", "",
             f"当前节气：**{pack.solar_term['name']}**（{pack.solar_term['date']}）——{pack.solar_term['phenology']}。",
             f"城市事件：{pack.solar_term['city_event']}。", "",
             "| 活动 | 时间 | 说明 |", "|---|---|---|"]
    for f in pack.festivals:
        lines.append(f"| {f['name']} | {f['when']} | {f['description']} |")
    lines += ["", "## 二十四节气全表", "", "| 节气 | 时节 | 大致日期 | 物候 | 城市事件 |", "|---|---|---|---|---|"]
    season_names = {k: v[0] for k, v in SEASONS.items()}
    for _key, tname, season, date, phenology, event, _w in SOLAR_TERMS:
        lines.append(f"| {tname} | {season_names[season]} | {date} | {phenology} | {event} |")
    return "\n".join(lines) + "\n"


def render_markdown(pack: CityPack) -> str:
    eco = pack.economy
    lines = [
        f"# {pack.name} · {pack.district}", "",
        f"> {pack.motto}", "",
        f"- 版本：{pack.version}（确定性种子 {pack.seed}）",
        f"- 节气：{pack.solar_term['name']}（{pack.solar_term['date']}，{pack.solar_term['phenology']}）",
        f"- 季节 / 天气：{pack.season} / {pack.weather}",
        f"- 人口：约 {eco['population_wan']} 万（虚构设定）",
        f"- 地标：{'、'.join(pack.landmarks)}",
        f"- 交通：{'、'.join(pack.transport)}",
        f"- 主角：{pack.resident}", "",
        "## 传统色板", "",
        "| 颜色 | 色值 | 拼音 | 角色 | 用途 |", "|---|---|---|---|---|",
    ]
    for c in pack.palette:
        lines.append(f"| {c['name']} | {c['hex']} | {c['pinyin']} | {c['role']} | {c['usage']} |")
    lines += ["", "## 街区（九坊）", "",
              "| 街区 | 功能 | 人口(万) | 代表建筑 | 说明 |", "|---|---|---|---|---|"]
    for n in pack.neighborhoods:
        lines.append(f"| {n['name']} | {n['function']} | {n['population_wan']} | {'、'.join(n['buildings'])} | {n['description']} |")
    lines += ["", "## 建筑", "",
              "| 建筑 | 类别 | 所在街区 | 高度(m) | 能耗等级 | 说明 |", "|---|---|---|---|---|---|"]
    for b in pack.buildings:
        lines.append(f"| {b['name']} | {b['category']} | {b['neighborhood']} | {b['height_m']} | {b['energy_rating']} | {b['description']} |")
    lines += ["", "## 居民 / NPC", ""]
    for npc in pack.npcs:
        lines.append(f"- **{npc['name']}**，{npc['age']}岁，{npc['occupation']}，住在{npc['home']}。"
                     f"性格{npc['trait']}，梦想是{npc['dream']}。口头禅：「{npc['quote']}」")
    lines += ["", "## 节日与事件", "",
              "| 活动 | 时间 | 说明 |", "|---|---|---|"]
    for f in pack.festivals:
        lines.append(f"| {f['name']} | {f['when']} | {f['description']} |")
    lines += ["", "## 经济与能源（虚构设定）", "",
              "- 产业占比：" + "、".join(f"{k} {v}%" for k, v in eco["industries_share_percent"].items()),
              "- 能源结构：" + "、".join(f"{k} {v}%" for k, v in eco["energy_mix_percent"].items()),
              f"- 科技指数 {eco['tech_level']} · 绿色指数 {eco['green_index']} · "
              f"幸福指数 {eco['happiness_index']} · 夜经济指数 {eco['night_economy_index']}",
              f"- {eco['note']}", "",
              "## 故事线", ""]
    for act in pack.storyline:
        lines.append(f"### {act['act']}：{act['title']}\n\n{act['summary']}\n")
    lines += ["## 概念图提示词（中文）", "", pack.image_prompt, "",
              "## Concept Prompt (English)", "", pack.image_prompt_en, "",
              f"## {pack.duration}秒视频提示词（中文）", "", pack.video_prompt, "",
              "## Video Prompt (English)", "", pack.video_prompt_en, "",
              "## 负面提示词", "", pack.negative_prompt, "",
              "## 抖音文案", "", pack.douyin_caption, ""]
    return "\n".join(lines)


def render_html(pack: CityPack) -> str:
    """Offline interactive city card with editorial layout and light/dark themes."""
    e = html.escape
    theme = _theme(pack.district_key, pack.weather_key, pack.palette)
    accent, secondary = theme["accent"], theme["secondary"]

    def swatch(c: dict) -> str:
        text = "#171310" if _luminance(c["hex"]) > 0.52 else "#f7f1e3"
        return (f'<div class="swatch" style="background:{_mix(c["hex"], "#0a101d", .12)};color:{text}">'
                f'<strong>{e(c["name"])}</strong><span>{c["hex"]} · {e(c["pinyin"])}</span>'
                f'<small>{e(c["role"])} · {e(c["usage"])}</small></div>')

    palette_cards = "".join(swatch(c) for c in pack.palette)
    hood_cards = "".join(
        f'<article class="card" data-search="{e(n["name"] + n["function"])}">'
        f'<h3><i style="background:{_mix(n["color"], "#f3ead8", .18)}"></i>{e(n["name"])}</h3>'
        f'<p class="meta">{e(n["function"])} · {n["population_wan"]} 万人</p><p>{e(n["description"])}</p>'
        f'<p class="meta">代表建筑：{e("、".join(n["buildings"]))}</p></article>'
        for n in pack.neighborhoods)
    npc_cards = "".join(
        f'<article class="card" data-search="{e(n["name"] + n["occupation"] + n["home"])}">'
        f'<h3>{e(n["name"])} <span class="meta">· {n["age"]} 岁</span></h3>'
        f'<p class="meta">{e(n["occupation"])}，住在{e(n["home"])}</p>'
        f'<p>性格{e(n["trait"])}，梦想是{e(n["dream"])}。</p><blockquote>「{e(n["quote"])}」</blockquote></article>'
        for n in pack.npcs)
    shot_rows = "".join(
        f"<tr><td>{s['shot']}</td><td>{e(s['time'])}</td><td>{e(s['shot_type'])}</td>"
        f"<td>{e(s['camera'])}</td><td>{e(s['visual'])}</td><td>{e(s['audio'])}</td></tr>"
        for s in pack.storyboard)
    festival_rows = "".join(
        f"<tr><td>{e(f['name'])}</td><td>{e(f['when'])}</td><td>{e(f['description'])}</td></tr>"
        for f in pack.festivals)
    story_html = "".join(
        f'<div class="act"><h3>{e(a["act"])}：{e(a["title"])}</h3><p>{e(a["summary"])}</p></div>'
        for a in pack.storyline)
    eco = pack.economy

    def bars(shares: dict) -> str:
        return "".join(
            f'<div class="bar"><span>{e(k)}</span><div><i style="width:{v}%"></i></div><b>{v}%</b></div>'
            for k, v in shares.items())

    chips = "".join(f'<span class="chip">{e(x)}</span>' for x in [
        pack.district, pack.solar_term["name"], pack.season, pack.weather, f"种子 {pack.seed}"])
    return f"""<!doctype html>
<html lang="zh-CN" data-theme="dark"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(pack.name)} · {e(pack.district)}</title>
<style>
:root{{--accent:{accent};--secondary:{secondary};--bg:#0a101d;--panel:#111a2c;--panel2:#0e1626;
--text:#ece4d3;--muted:#9fb3c4;--line:#ffffff22;--paper:#f3ead8}}
html[data-theme="light"]{{--bg:#f2ecdf;--panel:#fffaf0;--panel2:#f7f0df;--text:#262019;
--muted:#6d6252;--line:#3a2f1e26;--paper:#262019}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);
font-family:{SANS};line-height:1.65;transition:background .25s,color .25s}}
main{{max-width:1180px;margin:auto;padding:34px 22px 64px}}
.eyebrow{{color:var(--secondary);letter-spacing:.34em;font-size:13px;text-transform:uppercase}}
h1{{font-family:{SERIF};font-size:clamp(42px,7vw,76px);letter-spacing:.08em;line-height:1.08;margin:8px 0 6px}}
.motto{{font-family:{SERIF};font-size:clamp(19px,3vw,27px);color:var(--secondary);letter-spacing:.14em;margin:0 0 16px}}
.chip{{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:4px 13px;margin:0 7px 8px 0;color:var(--muted);font-size:14px}}
.toolbar{{position:sticky;top:12px;z-index:5;display:flex;flex-wrap:wrap;gap:9px;align-items:center;
background:color-mix(in srgb,var(--panel) 88%,transparent);backdrop-filter:blur(10px);
border:1px solid var(--line);border-radius:16px;padding:10px;margin:20px 0 16px}}
button,input{{background:var(--panel2);color:var(--text);border:1px solid var(--line);
border-radius:999px;padding:9px 17px;font-size:15px;font-family:inherit}}
button{{cursor:pointer}}button[aria-pressed="true"]{{background:var(--accent);color:#fff;border-color:transparent}}
button:focus-visible,input:focus-visible{{outline:2px solid var(--secondary);outline-offset:2px}}
input{{flex:1;min-width:190px;border-radius:999px}}
.hero svg{{width:100%;height:auto;display:block;border-radius:22px;border:1px solid var(--line)}}
section{{background:var(--panel);border:1px solid var(--line);border-radius:20px;padding:24px;margin:18px 0}}
h2{{font-family:{SERIF};letter-spacing:.12em;font-size:27px;margin:0 0 16px}}
h2::before{{content:"";display:inline-block;width:5px;height:24px;background:var(--accent);margin-right:12px;vertical-align:-3px}}
h3{{font-family:{SERIF};letter-spacing:.05em;margin:0 0 7px}}h3 i{{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:9px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(245px,1fr));gap:14px}}
.card{{background:var(--panel2);border:1px solid var(--line);border-radius:16px;padding:17px}}
.meta{{color:var(--muted)}}.swatch{{min-height:118px;border-radius:16px;padding:14px;display:flex;
flex-direction:column;justify-content:flex-end;gap:2px}}.swatch strong{{font-family:{SERIF};font-size:22px;letter-spacing:.1em}}
.swatch span,.swatch small{{opacity:.82}}
.table-wrap{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;min-width:640px}}
td,th{{border-bottom:1px solid var(--line);padding:9px 10px;text-align:left;vertical-align:top}}
th{{color:var(--muted);font-weight:600}}blockquote{{color:var(--secondary);margin:9px 0 0;font-family:{SERIF}}}
.bar{{display:grid;grid-template-columns:150px 1fr 52px;gap:12px;align-items:center;margin:8px 0}}
.bar div{{height:9px;background:var(--line);border-radius:99px;overflow:hidden}}
.bar i{{display:block;height:100%;background:linear-gradient(90deg,var(--accent),var(--secondary));border-radius:99px}}
.act{{border-left:3px solid var(--accent);padding:2px 0 2px 16px;margin:16px 0}}
code{{display:block;white-space:pre-wrap;word-break:break-word;background:var(--panel2);
border:1px solid var(--line);border-radius:14px;padding:16px;font-family:inherit}}
.hidden{{display:none!important}}footer{{color:var(--muted);text-align:center;padding:26px 0 4px;font-size:14px}}
@media(max-width:640px){{main{{padding:24px 14px 48px}}section{{padding:18px}}.bar{{grid-template-columns:104px 1fr 46px}}}}
@media(prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
@media print{{.toolbar{{display:none}}body{{background:#fff;color:#111}}section{{break-inside:avoid}}}}
</style></head><body><main>
<p class="eyebrow">{e(DISTRICTS[pack.district_key]['title_en'])} · Oriental Cyber City</p>
<h1>{e(pack.name)}</h1><p class="motto">{e(pack.motto)}</p><p>{chips}</p>
<div class="toolbar" role="toolbar" aria-label="视图工具">
<button id="btn-skyline" aria-pressed="true" onclick="showView('skyline')">天际线</button>
<button id="btn-map" aria-pressed="false" onclick="showView('map')">街区地图</button>
<button id="btn-poster" aria-pressed="false" onclick="showView('poster')">海报</button>
<input id="search" type="search" placeholder="搜索街区 / 居民…" aria-label="搜索街区或居民" oninput="filterCards(this.value)">
<button onclick="toggleTheme()" aria-label="切换明暗主题">明暗</button></div>
<div class="hero" id="view-skyline">{pack.svg}</div>
<div class="hero hidden" id="view-map">{pack.map_svg}</div>
<div class="hero hidden" id="view-poster">{make_poster_svg(pack)}</div>
<section><h2>传统色板</h2><div class="grid">{palette_cards}</div></section>
<section><h2>街区 · 九坊</h2><div class="grid">{hood_cards}</div></section>
<section><h2>居民 / NPC</h2><div class="grid">{npc_cards}</div></section>
<section><h2>节日与事件</h2><div class="table-wrap"><table><tr><th>活动</th><th>时间</th><th>说明</th></tr>{festival_rows}</table></div></section>
<section><h2>经济与能源（虚构设定）</h2><p class="meta">人口约 {eco['population_wan']} 万 · 科技 {eco['tech_level']} · 绿色 {eco['green_index']} · 幸福 {eco['happiness_index']} · 夜经济 {eco['night_economy_index']}</p>
<h3>产业占比</h3>{bars(eco['industries_share_percent'])}<h3>能源结构</h3>{bars(eco['energy_mix_percent'])}</section>
<section><h2>故事线</h2>{story_html}</section>
<section><h2>{pack.duration} 秒分镜表</h2><div class="table-wrap"><table><tr><th>#</th><th>时间</th><th>景别</th><th>运镜</th><th>画面</th><th>声音</th></tr>{shot_rows}</table></div></section>
<section><h2>概念图提示词</h2><code id="img-prompt">{e(pack.image_prompt)}</code>
<p><button onclick="copyText('img-prompt',this)">复制中文提示词</button></p><code>{e(pack.image_prompt_en)}</code></section>
<section><h2>视频提示词</h2><code id="vid-prompt">{e(pack.video_prompt)}</code>
<p><button onclick="copyText('vid-prompt',this)">复制视频提示词</button></p><code>{e(pack.video_prompt_en)}</code></section>
<section><h2>发布文案</h2><code id="caption">{e(pack.douyin_caption)}</code>
<p><button onclick="copyText('caption',this)">复制文案</button></p></section>
<footer>东方赛博城市生成器 {pack.version} · 离线生成 · 同一种子生成同一座城市</footer>
<script>
function showView(v){{['skyline','map','poster'].forEach(k=>{{
document.getElementById('view-'+k).classList.toggle('hidden',k!==v);
document.getElementById('btn-'+k).setAttribute('aria-pressed',k===v);}});}}
function filterCards(q){{document.querySelectorAll('[data-search]').forEach(el=>{{
el.classList.toggle('hidden',!!q&&!el.dataset.search.includes(q));}});}}
function copyText(id,btn){{const t=document.getElementById(id).innerText;
const done=()=>{{const old=btn.textContent;btn.textContent='已复制';setTimeout(()=>btn.textContent=old,1400);}};
if(navigator.clipboard){{navigator.clipboard.writeText(t).then(done).catch(done);}}else{{done();}}}}
function toggleTheme(){{const r=document.documentElement;
r.dataset.theme=r.dataset.theme==='light'?'dark':'light';}}
</script></main></body></html>"""


# ---------------------------------------------------------------------------
# CLI: generate (default, backward compatible) / batch / list / calendar /
# storyboard / validate
# ---------------------------------------------------------------------------

def _add_city_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--name", default="长安星港")
    parser.add_argument("--district", choices=sorted(DISTRICTS), default="changan")
    parser.add_argument("--season", choices=sorted(SEASONS), default="spring")
    parser.add_argument("--weather", choices=sorted(WEATHERS), default="rain")
    parser.add_argument("--solar-term", choices=sorted(SOLAR_TERM_INDEX), default=None,
                        help="二十四节气 key，如 dongzhi；指定后自动决定季节")
    parser.add_argument("--seed", type=int, default=20261221)
    parser.add_argument("--npc-count", type=int, default=5)
    parser.add_argument("--duration", type=int, choices=[10, 15, 30, 60], default=10)
    parser.add_argument("--ratio", choices=["16:9", "9:16", "1:1", "21:9"], default="16:9")


def _pack_from_args(args: argparse.Namespace) -> CityPack:
    return build_city(args.name, args.district, args.seed, args.season, args.weather,
                      solar_term_key=args.solar_term, npc_count=args.npc_count,
                      duration=args.duration, ratio=args.ratio)


def _write(path: str, content: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def cmd_generate(args: argparse.Namespace) -> int:
    pack = _pack_from_args(args)
    _write(args.out, pack.svg)
    written = [args.out]
    if args.map:
        _write(args.map, pack.map_svg); written.append(args.map)
    if getattr(args, "poster", None):
        _write(args.poster, make_poster_svg(pack, args.poster_format)); written.append(args.poster)
    if getattr(args, "wallpaper", None):
        _write(args.wallpaper, make_poster_svg(pack, "portrait")); written.append(args.wallpaper)
    if getattr(args, "share", None):
        _write(args.share, make_poster_svg(pack, "square")); written.append(args.share)
    if args.html:
        _write(args.html, render_html(pack)); written.append(args.html)
    if args.markdown:
        _write(args.markdown, render_markdown(pack)); written.append(args.markdown)
    if args.storyboard:
        content = {"md": render_storyboard_markdown(pack),
                   "csv": render_storyboard_csv(pack),
                   "json": json.dumps(pack.storyboard, ensure_ascii=False, indent=2)}[args.storyboard_format]
        _write(args.storyboard, content); written.append(args.storyboard)
    if args.calendar:
        _write(args.calendar, render_calendar_markdown(pack)); written.append(args.calendar)
    if args.json_out:
        _write(args.json_out, json.dumps(pack_to_dict(pack), ensure_ascii=False, indent=2))
        written.append(args.json_out)
    if args.json:
        data = pack_to_dict(pack)
        data["svg_path"] = args.out
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(pack))
        print("已保存：" + "、".join(written))
    return 0


def cmd_batch(args: argparse.Namespace) -> int:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    districts = sorted(DISTRICTS) if args.district == "all" else [args.district]
    index = ["# 东方赛博城市批量生成索引", ""]
    packs: list[CityPack] = []
    total = 0
    for district in districts:
        for i in range(args.count):
            seed = args.seed + total
            pack = build_city(f"{DISTRICTS[district]['title']}·{seed}", district, seed,
                              args.season, args.weather, solar_term_key=args.solar_term,
                              npc_count=args.npc_count, duration=args.duration, ratio=args.ratio)
            stem = f"{district}-{seed}"
            _write(str(out_dir / f"{stem}.svg"), pack.svg)
            _write(str(out_dir / f"{stem}-map.svg"), pack.map_svg)
            _write(str(out_dir / f"{stem}-poster.svg"), make_poster_svg(pack))
            _write(str(out_dir / f"{stem}.md"), render_markdown(pack))
            _write(str(out_dir / f"{stem}.html"), render_html(pack))
            _write(str(out_dir / f"{stem}-storyboard.md"), render_storyboard_markdown(pack))
            _write(str(out_dir / f"{stem}.json"),
                   json.dumps(pack_to_dict(pack), ensure_ascii=False, indent=2))
            packs.append(pack)
            index.append(f"- [{pack.name}]({stem}.md) · {pack.solar_term['name']} · "
                         f"[天际线]({stem}.svg) · [地图]({stem}-map.svg) · "
                         f"[分镜]({stem}-storyboard.md) · [HTML]({stem}.html)")
            total += 1
    if len(packs) >= 2:
        _write(str(out_dir / "gallery.svg"), make_gallery_svg(packs))
        _write(str(out_dir / "gallery.html"), render_gallery_html(packs))
        index += ["", "- [六城画廊 SVG](gallery.svg) · [画廊 HTML](gallery.html)"]
    _write(str(out_dir / "index.md"), "\n".join(index) + "\n")
    print(f"批量生成完成：{total} 座城市，输出目录 {out_dir}，索引 {out_dir / 'index.md'}")
    return 0


def cmd_gallery(args: argparse.Namespace) -> int:
    presets = [
        ("changan", "autumn", "sunset"), ("jiangnan", "spring", "rain"),
        ("dunhuang", "summer", "clear"), ("shanhai", "winter", "snow"),
        ("luoyang", "spring", "sunset"), ("chengdu", "autumn", "fog"),
    ]
    packs = [build_city(DISTRICTS[d]["title"], d, args.seed + i, season, weather)
             for i, (d, season, weather) in enumerate(presets)]
    written = []
    if args.out:
        _write(args.out, make_gallery_svg(packs)); written.append(args.out)
    if args.html:
        _write(args.html, render_gallery_html(packs)); written.append(args.html)
    if args.markdown:
        lines = ["# 东方赛博 · 六城画廊", ""]
        lines += [f"- **{p.district}**：{p.motto}（{p.solar_term['name']}，种子 {p.seed}）" for p in packs]
        _write(args.markdown, "\n".join(lines) + "\n"); written.append(args.markdown)
    print("画廊已保存：" + "、".join(written))
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    if args.kind == "districts":
        for key, info in DISTRICTS.items():
            print(f"{key:10s} {info['title']} / {info['title_en']} — {info['motto']}")
    elif args.kind == "terms":
        for key, name, season, date, phenology, _event, _w in SOLAR_TERMS:
            print(f"{key:12s} {name}（{SEASONS[season][0]}，{date}）{phenology}")
    elif args.kind == "colors":
        for name, hex_value, pinyin, usage in TRADITIONAL_COLORS:
            print(f"{name:6s} {hex_value} {pinyin:12s} {usage}")
    elif args.kind == "buildings":
        for name, category, desc in BUILDING_TYPES:
            print(f"{name:10s} [{category}] {desc}")
    return 0


def cmd_calendar(args: argparse.Namespace) -> int:
    pack = _pack_from_args(args)
    content = render_calendar_markdown(pack)
    if args.out:
        _write(args.out, content)
        print(f"日历已保存：{args.out}")
    else:
        print(content)
    return 0


def cmd_storyboard(args: argparse.Namespace) -> int:
    pack = _pack_from_args(args)
    content = {"md": render_storyboard_markdown(pack),
               "csv": render_storyboard_csv(pack),
               "json": json.dumps(pack.storyboard, ensure_ascii=False, indent=2)}[args.format]
    if args.out:
        _write(args.out, content)
        print(f"分镜表已保存：{args.out}")
    else:
        print(content)
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    pack = _pack_from_args(args)
    issues = validate_pack(pack)
    if issues:
        print("校验未通过：")
        for issue in issues:
            print(f"- {issue}")
        return 1
    print(f"校验通过：{pack.name}（{pack.district}，{pack.solar_term['name']}，种子 {pack.seed}）"
          f"街区 {len(pack.neighborhoods)}、NPC {len(pack.npcs)}、分镜 {len(pack.storyboard)} 镜。")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="oriental-cyber-city",
        description="东方赛博城市生成器 1.1.0：离线生成城市、地图、节气、居民、故事与短视频分镜。")
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    sub = parser.add_subparsers(dest="command")

    gen = sub.add_parser("generate", help="生成一座城市（默认命令）")
    _add_city_args(gen)
    gen.add_argument("--out", default="city.svg", help="天际线 SVG 输出路径")
    gen.add_argument("--map", help="街区地图 SVG 输出路径")
    gen.add_argument("--poster", help="海报 SVG 输出路径")
    gen.add_argument("--poster-format", choices=sorted(POSTER_FORMATS), default="landscape",
                     help="landscape 横版海报 / portrait 竖版壁纸 / square 方形分享图")
    gen.add_argument("--wallpaper", help="竖版壁纸 SVG（9:16）输出路径")
    gen.add_argument("--share", help="方形社交分享图 SVG（1:1）输出路径")
    gen.add_argument("--html", help="交互 HTML 城市卡片输出路径")
    gen.add_argument("--markdown", help="Markdown 设定集输出路径")
    gen.add_argument("--storyboard", help="分镜表输出路径")
    gen.add_argument("--storyboard-format", choices=["md", "csv", "json"], default="md")
    gen.add_argument("--calendar", help="节气节日日历 Markdown 输出路径")
    gen.add_argument("--json-out", help="城市 JSON 数据输出路径")
    gen.add_argument("--json", action="store_true", help="以 JSON 输出到终端")
    gen.set_defaults(func=cmd_generate)

    batch = sub.add_parser("batch", help="批量生成多座城市")
    batch.add_argument("--district", choices=["all"] + sorted(DISTRICTS), default="all")
    batch.add_argument("--count", type=int, default=1, help="每个城市类型生成数量")
    batch.add_argument("--season", choices=sorted(SEASONS), default="spring")
    batch.add_argument("--weather", choices=sorted(WEATHERS), default="rain")
    batch.add_argument("--solar-term", choices=sorted(SOLAR_TERM_INDEX), default=None)
    batch.add_argument("--seed", type=int, default=20261221)
    batch.add_argument("--npc-count", type=int, default=5)
    batch.add_argument("--duration", type=int, choices=[10, 15, 30, 60], default=10)
    batch.add_argument("--ratio", choices=["16:9", "9:16", "1:1", "21:9"], default="16:9")
    batch.add_argument("--out-dir", default="batch-output")
    batch.set_defaults(func=cmd_batch)

    gal = sub.add_parser("gallery", help="生成六城画廊（SVG / HTML / Markdown）")
    gal.add_argument("--seed", type=int, default=20261221)
    gal.add_argument("--out", default="gallery.svg", help="画廊 SVG 输出路径")
    gal.add_argument("--html", help="画廊 HTML 输出路径")
    gal.add_argument("--markdown", help="画廊 Markdown 索引输出路径")
    gal.set_defaults(func=cmd_gallery)

    lst = sub.add_parser("list", help="列出城市类型 / 节气 / 传统色 / 建筑")
    lst.add_argument("kind", choices=["districts", "terms", "colors", "buildings"])
    lst.set_defaults(func=cmd_list)

    cal = sub.add_parser("calendar", help="输出节气与节日日历")
    _add_city_args(cal)
    cal.add_argument("--out", help="输出 Markdown 路径（省略则打印）")
    cal.set_defaults(func=cmd_calendar)

    sb = sub.add_parser("storyboard", help="输出短视频分镜表")
    _add_city_args(sb)
    sb.add_argument("--format", choices=["md", "csv", "json"], default="md")
    sb.add_argument("--out", help="输出路径（省略则打印）")
    sb.set_defaults(func=cmd_storyboard)

    val = sub.add_parser("validate", help="校验生成城市的一致性")
    _add_city_args(val)
    val.set_defaults(func=cmd_validate)
    return parser


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    # Backward compatibility: old-style flags without a subcommand = generate.
    if not argv or argv[0].startswith("-") and argv[0] not in ("-h", "--help", "--version"):
        argv = ["generate"] + argv
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except ValueError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
