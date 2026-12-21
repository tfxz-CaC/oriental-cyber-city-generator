# CLI 手册

入口：`python3 city_generator.py <子命令> [参数]`。省略子命令时等价于 `generate`（兼容 0.x 用法）。`--version` 显示版本，`-h` 显示帮助。

## generate — 生成一座城市

| 参数 | 默认 | 说明 |
|---|---|---|
| `--name` | 长安星港 | 城市名 |
| `--district` | changan | changan / jiangnan / dunhuang / shanhai / luoyang / chengdu |
| `--season` | spring | spring / summer / autumn / winter |
| `--weather` | rain | clear / rain / fog / snow / sunset |
| `--solar-term` | 按季节与种子决定 | 二十四节气 key（lichun … dahan），指定后自动决定季节 |
| `--seed` | 20261221 | 确定性随机种子 |
| `--npc-count` | 5 | 居民数量 |
| `--duration` | 10 | 分镜时长：10 / 15 / 30 / 60 秒 |
| `--ratio` | 16:9 | 16:9 / 9:16 / 1:1 / 21:9 |
| `--out` | city.svg | 天际线 SVG 路径 |
| `--map` | — | 街区地图 SVG 路径 |
| `--poster` | — | 海报 SVG 路径 |
| `--poster-format` | landscape | landscape 横版 1920×1080 / portrait 竖版 1080×1920 / square 方形 1440×1440 |
| `--wallpaper` | — | 竖版壁纸 SVG（9:16）路径 |
| `--share` | — | 方形社交分享图 SVG（1:1）路径 |
| `--html` | — | 交互 HTML 路径 |
| `--markdown` | — | Markdown 设定集路径 |
| `--storyboard` | — | 分镜表路径 |
| `--storyboard-format` | md | md / csv / json |
| `--calendar` | — | 节气节日日历 Markdown 路径 |
| `--json-out` | — | 城市 JSON 数据路径 |
| `--json` | 关 | 以 JSON 输出到终端 |

## batch — 批量生成

```bash
python3 city_generator.py batch --district all --count 2 --seed 100 --out-dir examples/batch
```

每座城市产出天际线、地图、海报、设定集、HTML、分镜、JSON 七个文件，并生成 `index.md` 索引与六城画廊（`gallery.svg` / `gallery.html`）。种子从 `--seed` 起逐城递增，保证可复现。

## gallery — 六城画廊

```bash
python3 city_generator.py gallery --seed 20261221 \
  --out examples/gallery.svg --html examples/gallery.html --markdown examples/gallery.md
```

按固定预设（长安秋日落、江南春雨、敦煌夏晴、山海冬雪、洛阳春晚、成都秋雾）生成六城画廊 SVG（1800×1240）、离线 HTML 与 Markdown 索引。

## list — 查看目录

```bash
python3 city_generator.py list districts   # 城市类型
python3 city_generator.py list terms       # 二十四节气
python3 city_generator.py list colors      # 中国传统色
python3 city_generator.py list buildings   # 建筑类型
```

## calendar / storyboard / validate

```bash
python3 city_generator.py calendar --district luoyang --solar-term qingming --out calendar.md
python3 city_generator.py storyboard --district dunhuang --duration 15 --format csv --out shots.csv
python3 city_generator.py validate --district chengdu --seed 42
```

`validate` 检查产业/能源占比合计、街区与 NPC 唯一性、SVG 结构、色板与节气合法性；通过返回 0，未通过返回 1 并列出问题。
