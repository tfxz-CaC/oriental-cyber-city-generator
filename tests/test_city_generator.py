import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from city_generator import (
    DISTRICTS, SOLAR_TERMS, TRADITIONAL_COLORS, VERSION,
    build_city, main, make_gallery_svg, make_poster_svg, pack_to_dict,
    render_calendar_markdown, render_gallery_html, render_html,
    render_markdown, render_storyboard_csv, render_storyboard_markdown,
    validate_pack,
)

ROOT = Path(__file__).resolve().parents[1]


class CityGeneratorTests(unittest.TestCase):
    def test_version_is_1_1_0(self):
        self.assertEqual(VERSION, "1.1.0")

    def test_city_is_deterministic(self):
        first = build_city("长安星港", "changan", 42, "autumn", "sunset")
        second = build_city("长安星港", "changan", 42, "autumn", "sunset")
        self.assertEqual(first.svg, second.svg)
        self.assertEqual(first.map_svg, second.map_svg)
        self.assertEqual(first.npcs, second.npcs)
        self.assertEqual(first.neighborhoods, second.neighborhoods)
        self.assertIn("榫卯", first.image_prompt)
        self.assertIn("0—2.5秒", first.video_prompt)

    def test_different_seed_changes_city(self):
        a = build_city("长安星港", "changan", 1)
        b = build_city("长安星港", "changan", 2)
        self.assertNotEqual(a.svg, b.svg)

    def test_all_districts_generate_lore(self):
        for district in DISTRICTS:
            pack = build_city("测试城市", district, 7)
            self.assertTrue(pack.landmarks)
            self.assertTrue(pack.transport)
            self.assertIn("#东方赛博", pack.douyin_caption)
            self.assertEqual(validate_pack(pack), [])

    def test_solar_terms_complete(self):
        self.assertEqual(len(SOLAR_TERMS), 24)
        seasons = [t[2] for t in SOLAR_TERMS]
        for season in ("spring", "summer", "autumn", "winter"):
            self.assertEqual(seasons.count(season), 6)

    def test_explicit_solar_term_sets_season(self):
        pack = build_city("冬城", "shanhai", 3, "summer", "snow", solar_term_key="dongzhi")
        self.assertEqual(pack.solar_term["name"], "冬至")
        self.assertEqual(pack.season, "冬")

    def test_palette_uses_traditional_colors(self):
        pack = build_city("长安星港", "changan", 42)
        names = {c[0] for c in TRADITIONAL_COLORS}
        self.assertGreaterEqual(len(pack.palette), 5)
        for color in pack.palette:
            self.assertIn(color["name"], names)
            self.assertRegex(color["hex"], r"^#[0-9A-Fa-f]{6}$")

    def test_neighborhoods_nine_unique_with_grid(self):
        pack = build_city("长安星港", "changan", 42)
        self.assertEqual(len(pack.neighborhoods), 9)
        self.assertEqual(len({n["name"] for n in pack.neighborhoods}), 9)
        cells = {(n["grid"]["row"], n["grid"]["col"]) for n in pack.neighborhoods}
        self.assertEqual(len(cells), 9)

    def test_npcs_unique_and_count_configurable(self):
        pack = build_city("长安星港", "changan", 42, npc_count=8)
        self.assertEqual(len(pack.npcs), 8)
        self.assertEqual(len({n["name"] for n in pack.npcs}), 8)
        for npc in pack.npcs:
            self.assertTrue(npc["occupation"] and npc["dream"] and npc["home"])

    def test_economy_shares_sum_to_100(self):
        for district in DISTRICTS:
            pack = build_city("测试", district, 11)
            self.assertEqual(sum(pack.economy["industries_share_percent"].values()), 100)
            self.assertEqual(sum(pack.economy["energy_mix_percent"].values()), 100)

    def test_storyline_and_festivals(self):
        pack = build_city("长安星港", "changan", 42)
        self.assertEqual(len(pack.storyline), 5)
        self.assertGreaterEqual(len(pack.festivals), 4)
        self.assertIn(pack.storyline[0]["summary"].split("，")[0], pack.storyline[0]["summary"])

    def test_storyboard_durations(self):
        for duration, shots in [(10, 4), (15, 5), (30, 6), (60, 6)]:
            pack = build_city("长安星港", "changan", 42, duration=duration)
            self.assertEqual(len(pack.storyboard), shots)
            self.assertTrue(pack.storyboard[0]["time"].startswith("0"))
            self.assertIn(f"{duration}", pack.storyboard[-1]["time"])

    def test_bilingual_prompts(self):
        pack = build_city("长安星港", "changan", 42)
        self.assertIn("no text, no watermark", pack.image_prompt_en)
        self.assertIn("continuous shot", pack.video_prompt_en)

    def test_exports_contain_story(self):
        pack = build_city("雨巷新城", "jiangnan", 9, "spring", "rain")
        self.assertIn(pack.story_hook, render_html(pack))
        self.assertIn(pack.npcs[0]["name"], render_markdown(pack))
        self.assertIn("分镜表", render_storyboard_markdown(pack))
        self.assertIn("shot,time", render_storyboard_csv(pack))
        self.assertIn("二十四节气全表", render_calendar_markdown(pack))

    def test_html_is_interactive_and_offline(self):
        pack = build_city("长安星港", "changan", 42)
        page = render_html(pack)
        self.assertIn("showView", page)
        self.assertIn("filterCards", page)
        self.assertIn("copyText", page)
        # No external resources (SVG xmlns namespace is not a fetched URL).
        self.assertNotIn('src="http', page)
        self.assertNotIn('href="http', page)
        self.assertNotIn("url(http", page)

    def test_pack_to_dict_json_serializable(self):
        pack = build_city("长安星港", "changan", 42)
        data = pack_to_dict(pack)
        self.assertNotIn("svg", data)
        json.dumps(data, ensure_ascii=False)

    def test_data_files_match_constants(self):
        terms = json.loads((ROOT / "data/solar_terms.json").read_text(encoding="utf-8"))
        colors = json.loads((ROOT / "data/traditional_colors.json").read_text(encoding="utf-8"))
        districts = json.loads((ROOT / "data/districts.json").read_text(encoding="utf-8"))
        self.assertEqual(len(terms), 24)
        self.assertEqual(len(colors), len(TRADITIONAL_COLORS))
        self.assertEqual(set(districts), set(DISTRICTS))

    def test_cli_subcommands(self):
        self.assertEqual(main(["list", "districts"]), 0)
        self.assertEqual(main(["validate", "--district", "chengdu", "--seed", "5"]), 0)
        self.assertEqual(main(["storyboard", "--district", "luoyang", "--duration", "15"]), 0)
        import tempfile, os
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(main(["gallery", "--out", os.path.join(tmp, "g.svg")]), 0)
            self.assertEqual(main(["generate", "--district", "jiangnan",
                                   "--out", os.path.join(tmp, "c.svg"),
                                   "--poster", os.path.join(tmp, "p.svg"),
                                   "--wallpaper", os.path.join(tmp, "w.svg"),
                                   "--share", os.path.join(tmp, "s.svg")]), 0)

    def test_poster_formats(self):
        pack = build_city("长安星港", "changan", 42, "autumn", "sunset")
        for fmt, size in [("landscape", 'width="1920" height="1080"'),
                          ("portrait", 'width="1080" height="1920"'),
                          ("square", 'width="1440" height="1440"')]:
            svg = make_poster_svg(pack, fmt)
            self.assertTrue(svg.startswith("<svg"))
            self.assertIn(size, svg)
            self.assertIn("长安星港", svg)
        self.assertEqual(make_poster_svg(pack), make_poster_svg(pack))
        with self.assertRaises(ValueError):
            make_poster_svg(pack, "unknown")

    def test_gallery_six_cities(self):
        svg = make_gallery_svg(seed=99)
        self.assertIn('width="1800" height="1240"', svg)
        for title in ("未来长安", "赛博江南", "敦煌星港", "山海云城", "牡丹洛阳", "蜀都云城"):
            self.assertIn(title, svg)
        self.assertEqual(svg, make_gallery_svg(seed=99))
        packs = [build_city("测试", d, 3) for d in DISTRICTS]
        page = render_gallery_html(packs)
        self.assertIn("六城画廊", page)
        self.assertNotIn('src="http', page)

    def test_visual_system_layers(self):
        pack = build_city("长安星港", "changan", 42, "autumn", "sunset")
        self.assertIn('width="1600" height="900"', pack.svg)
        self.assertIn('width="1600" height="1100"', pack.map_svg)
        self.assertIn("图例", pack.map_svg)
        page = render_html(pack)
        self.assertIn("toggleTheme", page)
        self.assertIn("view-poster", page)

    def test_unknown_values_are_rejected(self):
        with self.assertRaises(ValueError):
            build_city("测试", "unknown", 1)
        with self.assertRaises(ValueError):
            build_city("测试", "changan", 1, "unknown")
        with self.assertRaises(ValueError):
            build_city("测试", "changan", 1, "spring", "unknown")
        with self.assertRaises(ValueError):
            build_city("测试", "changan", 1, solar_term_key="unknown")
        with self.assertRaises(ValueError):
            build_city("测试", "changan", 1, duration=12)
        with self.assertRaises(ValueError):
            build_city("", "changan", 1)
        with self.assertRaises(ValueError):
            build_city("测试", "changan", 1, npc_count=0)


if __name__ == "__main__":
    unittest.main()
