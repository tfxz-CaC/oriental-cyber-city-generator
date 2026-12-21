# 东方赛博城市生成器 Oriental Cyber City Generator

把榫卯结构、青铜纹样、唐制屋檐、全息山水与未来城市结合起来，一键生成一座属于你的东方未来城市——带街区地图、二十四节气、传统色板、居民、节日、经济能源、故事线和短视频分镜。

> Generate deterministic Oriental cyberpunk cities offline: SVG skylines & district maps, 24 solar terms, traditional Chinese palettes, neighborhoods, NPCs, festivals, economy/energy, storylines, bilingual AI prompts, and short-video storyboards. Zero dependencies, same seed = same city.

![东方赛博 · 六城画廊](examples/gallery.svg)

![未来长安](examples/changan.svg)

## 1.1.0 功能

- **6 种城市**：未来长安、赛博江南、敦煌星港、山海云城、牡丹洛阳、蜀都云城
- **二十四节气系统**：物候、城市事件、节气节日日历；指定节气自动决定季节
- **中国传统色板**：24 种传统色（朱红、石青、黛青、月白……），每城生成带角色的色板
- **分层视觉引擎（1.1.0）**：1600×900 天际线，三层景深、每城标志性地标、克制的传统色明度阶梯、雾气与水面倒影、留白排版
- **海报 / 壁纸 / 分享图**：横版海报 1920×1080、竖版壁纸 1080×1920、方形分享图 1440×1440，含竖排字与色板条
- **六城画廊**：`gallery` 子命令一键生成 1800×1240 画廊 SVG 与离线 HTML
- **街区系统**：九坊街区（文化/市集/栖居/工坊/学宫/生态/空港/能源/水巷）+ 制图风格街区地图 SVG（街巷、河流桥梁、图例侧栏、指北针、比例尺）
- **建筑系统**：16 种建筑类型，含类别、高度、能耗等级
- **居民 / NPC**：姓名、年龄、职业、性格、梦想、口头禅、居住街区，数量可调
- **节日事件**：城市庆典 + 节气事件日历
- **经济与能源**：产业占比、能源结构（合计 100%）、科技/绿色/幸福/夜经济指数（虚构设定）
- **故事线**：五幕结构（入城→相遇→穿城→庆典→留白）
- **短视频分镜**：10/15/30/60 秒，逐镜头景别、运镜、画面、声音、中英提示词；可导出 Markdown / CSV / JSON
- **双语提示词**：中文 + English 概念图与视频提示词、负面提示词、抖音文案
- **交互 HTML**：编辑式排版、天际线/地图/海报三视图、明暗主题、搜索过滤、一键复制，完全离线无 CDN
- **批量生成**：一次生成多城，自动产出索引页
- **确定性种子**：同一种子 + 同参数 = 同一座城市；离线、零依赖（Python 3.11+ 标准库）

## 快速开始

```bash
# 生成一座城市（天际线 + 地图 + HTML + 设定集 + 分镜 + 日历 + JSON）
python3 city_generator.py generate \
  --name "长安星港" --district changan \
  --solar-term dongzhi --weather snow --seed 20261221 \
  --duration 30 --ratio 9:16 \
  --out examples/changan.svg --map examples/changan-map.svg \
  --poster examples/changan-poster.svg --wallpaper examples/changan-wallpaper.svg \
  --share examples/changan-share.svg \
  --html examples/changan.html --markdown examples/changan.md \
  --storyboard examples/changan-storyboard.md \
  --calendar examples/changan-calendar.md \
  --json-out examples/changan.json

# 旧版用法仍然兼容（省略子命令）
python3 city_generator.py --district jiangnan --season spring --weather rain

# 批量生成全部 6 种城市（含每城海报与六城画廊）
python3 city_generator.py batch --district all --count 1 --out-dir examples/batch

# 只生成六城画廊
python3 city_generator.py gallery --out examples/gallery.svg --html examples/gallery.html --markdown examples/gallery.md

# 查看目录：城市 / 节气 / 传统色 / 建筑
python3 city_generator.py list districts
python3 city_generator.py list terms
python3 city_generator.py list colors
python3 city_generator.py list buildings

# 单独输出日历 / 分镜 / 校验
python3 city_generator.py calendar --district luoyang --solar-term qingming
python3 city_generator.py storyboard --district dunhuang --duration 15 --format csv
python3 city_generator.py validate --district chengdu --seed 42
```

完整参数见 [docs/cli.md](docs/cli.md)，数据字段见 [docs/data-dictionary.md](docs/data-dictionary.md)。

## 示例

- [六城画廊](examples/gallery.svg) · [画廊 HTML](examples/gallery.html)
- [未来长安设定集](examples/changan.md) · [交互 HTML](examples/changan.html) · [街区地图](examples/changan-map.svg) · [海报](examples/changan-poster.svg) · [壁纸](examples/changan-wallpaper.svg) · [分享图](examples/changan-share.svg) · [分镜表](examples/changan-storyboard.md) · [节气日历](examples/changan-calendar.md)
- [赛博江南](examples/jiangnan.md) · [敦煌星港](examples/dunhuang.md) · [山海云城](examples/shanhai.md) · [牡丹洛阳](examples/luoyang.md) · [蜀都云城](examples/chengdu.md)
- [批量生成索引](examples/batch/index.md)

## 项目结构

```text
.
├── city_generator.py        # 核心生成器 + CLI（零依赖）
├── data/                    # 数据文件（节气 / 传统色 / 城市 / 建筑）
│   ├── solar_terms.json
│   ├── traditional_colors.json
│   ├── districts.json
│   └── building_types.json
├── examples/                # 六城示例 + 批量示例
├── tests/                   # 单元测试
├── docs/
│   ├── design.md            # 设计说明
│   ├── cli.md               # CLI 手册
│   ├── data-dictionary.md   # 数据字典
│   └── inspiration.md       # 灵感来源与致谢
├── pyproject.toml
└── README.md
```

## 设计原则

1. 中国文化不是贴纸：建筑结构、色彩、纹样、节气和生活方式共同进入城市系统。
2. 先生成参考图，再生成视频；一条视频只完成一个主要镜头运动。
3. 同一随机种子可复现，方便反复修改和比较。
4. 所有城市、人物与数值为原创虚构设定，不冒充真实历史建筑复原或真实城市数据。
5. 离线、零依赖、无追踪；生成的 HTML 不引用任何外部资源。

## 灵感来源

产品思路参考了若干优秀开源项目（仅借鉴思路，未复制代码、文本或素材），详见 [docs/inspiration.md](docs/inspiration.md)：

- processing/p5.js — 参数化创意编码与构图
- Azgaar/Fantasy-Map-Generator — 分层交互地图
- williamngan/pts — 几何与矢量视觉系统
- zerosoul/chinese-colors — 中国传统色文化
- meodai/poline / SimeonGriggs/tints.dev — 感知均匀色板与明度阶梯
- josauder/procedural_city_generation — 程序化城市生成
- Megacosm-Generator — 城市 / NPC / 传说设定生成

## 路线图

- [x] 城市街区与交互地图
- [x] 二十四节气天气系统
- [x] 居民职业、节日和城市事件生成
- [x] 分镜表与短视频批量导出
- [x] 中英双语提示词
- [x] 海报 / 壁纸 / 分享图与六城画廊（1.1.0）
- [ ] 非遗纹样与地方建筑主题包
- [ ] 城市事件模拟（按节气推进一年）
- [ ] Web 版在线生成器

## 参与贡献

欢迎提交新的城市主题、建筑母题、节气事件和示例。提交前请运行：

```bash
python3 -m unittest discover -s tests
```

详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## License

MIT
