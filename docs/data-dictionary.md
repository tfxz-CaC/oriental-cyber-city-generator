# 数据字典

`build_city(...)` 返回 `CityPack`；`pack_to_dict(pack)` 可转为 JSON 可序列化字典（默认不含 SVG 大字段）。

| 字段 | 类型 | 说明 |
|---|---|---|
| name / district / district_key | str | 城市名 / 城市类型名 / 类型 key |
| season / weather | str | 季节（春夏秋冬）/ 天气描述 |
| season_key / weather_key | str | 季节 / 天气 key（供海报与画廊复用场景） |
| seed | int | 确定性随机种子 |
| motto | str | 城市口号 |
| solar_term | dict | key、name、season、date、phenology（物候）、city_event |
| palette | list[dict] | name、hex、pinyin、role、usage |
| neighborhoods | list[dict] | id、name、function、color、grid{row,col}、population_wan、buildings、landmark、description |
| buildings | list[dict] | name、category、description、neighborhood、height_m、energy_rating |
| npcs | list[dict] | name、age、occupation、trait、dream、quote、home |
| festivals | list[dict] | name、when、description |
| economy | dict | population_wan、industries_share_percent、energy_mix_percent、tech/green/happiness/night_economy 指数、note |
| storyline | list[dict] | act、title、summary（五幕） |
| storyboard | list[dict] | shot、time、shot_type、camera、visual、audio、prompt_zh、prompt_en |
| landmarks / transport | list[str] | 地标 / 交通 |
| resident / story_hook | str | 主角 / 故事钩子 |
| image_prompt / video_prompt | str | 中文概念图 / 视频提示词 |
| image_prompt_en / video_prompt_en | str | 英文提示词 |
| negative_prompt / douyin_caption | str | 负面提示词 / 发布文案 |
| svg / map_svg | str | 天际线 SVG（1600×900）/ 街区地图 SVG（1600×1100）；海报与画廊由 `make_poster_svg` / `make_gallery_svg` 按需生成，不存入 JSON |
| ratio / duration / version | str/int/str | 画幅 / 分镜时长 / 生成器版本 |

## data/ 数据文件

- `data/solar_terms.json` — 二十四节气（key、name、season、approx_date、phenology、city_event、weather_bias）
- `data/traditional_colors.json` — 中国传统色（name、hex、pinyin、usage）
- `data/districts.json` — 六种城市原型（母题、地标、交通、建筑、产业、能源、节日、口号、色板）
- `data/building_types.json` — 建筑类型（name、category、description）

数据文件与代码内目录保持一致，由测试 `test_data_files_match_constants` 校验。经济与人口为虚构设定数值，不代表真实城市数据。
