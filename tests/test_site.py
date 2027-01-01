import os, re, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROUTES = ["", "collections", "products", "about", "contact", "new-arrivals", "dresses", "sarees", "abayas", "accessories", "sale"]

def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()

def lum(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

class SiteTests(unittest.TestCase):
    def pages(self):
        return {r: read(r, "index.html") if r else read("index.html") for r in ROUTES}

    def test_routes_exist(self):
        for r in ROUTES:
            self.assertTrue(os.path.exists(os.path.join(ROOT, r, "index.html")), r)
        self.assertTrue(os.path.exists(os.path.join(ROOT, "404.html")))

    def test_clean_relative_urls(self):
        for r, html in self.pages().items():
            self.assertNotIn(".html", html, r)
            self.assertNotIn('href="/', html, r)
            self.assertNotIn('src="/', html, r)
            self.assertNotIn("priantaboutique.com", html, r)

    def test_relative_links_resolve(self):
        for r, html in self.pages().items():
            base = os.path.join(ROOT, r)
            for href in re.findall(r'(?:href|src)="([^"#]+)"', html):
                if href.startswith("http"):
                    continue
                target = os.path.normpath(os.path.join(base, href.split("?")[0]))
                if href.endswith("/"):
                    target = os.path.join(target, "index.html")
                self.assertTrue(os.path.exists(target), (r, href))

    def test_unique_titles_and_canonicals(self):
        titles, cans = [], []
        for html in self.pages().values():
            titles.append(re.search(r"<title>([^<]+)</title>", html).group(1))
            cans.append(re.search(r'rel="canonical" href="([^"]+)"', html).group(1))
            self.assertIn('name="description"', html)
            self.assertIn("application/ld+json", html)
        self.assertEqual(len(set(titles)), 11)
        self.assertEqual(len(set(cans)), 11)
        for c in cans:
            self.assertTrue(c.startswith("https://hriduan-workspace.github.io/prianta-boutique"))
            self.assertTrue(c.endswith("/"))

    def test_concept_structure(self):
        home = self.pages()[""]
        for text in ["New Arrivals", "Dresses", "Sarees", "Abayas", "Accessories", "Sale",
                     "Elegance", "made personal", "Grace in every detail", "New Season",
                     "Find your occasion", "Everyday Grace", "Festive and Family", "Modest Edit",
                     "Bridal and Occasion", "Modest, beautifully considered",
                     "For your most special days", "Join the Prianta circle",
                     "Premium fabrics", "Modest by design"]:
            self.assertIn(text, home)

    def test_theme_parity_and_contrast(self):
        tokens = read("assets", "tokens.css")
        blocks = re.findall(r"\{([^}]+)\}", tokens)
        self.assertEqual(len(blocks), 2)
        for block in blocks:
            vals = dict(re.findall(r"(--[a-z0-9-]+):(#[0-9a-f]{6})", block))
            for fg in ["--text", "--muted", "--accent"]:
                self.assertGreaterEqual(ratio(vals[fg], vals["--bg"]), 4.5, (fg, vals))

    def test_sitemap_and_robots(self):
        sm = read("sitemap.xml")
        self.assertNotIn(".html", sm)
        self.assertNotIn("priantaboutique.com", sm)
        self.assertEqual(sm.count("<url>"), 11)
        self.assertIn("hriduan-workspace.github.io/prianta-boutique/sitemap.xml", read("robots.txt"))

    def test_honesty_rules(self):
        allhtml = "".join(self.pages().values())
        self.assertIn("51 percent", allhtml)
        self.assertIn("SwiftHaul", allhtml)
        self.assertIn("Not stated", allhtml)
        self.assertNotRegex(allhtml, r"\u09f3\s*[0-9]")
        self.assertNotRegex(allhtml, r",\s+(and|or|but)\b")
        for banned in ["Halloween", "Christmas"]:
            self.assertNotIn(banned, allhtml)

    def test_accessibility_and_responsive(self):
        css = read("assets", "site.css")
        for bp in ["640px", "768px", "1024px", "1920px"]:
            self.assertIn(bp, css)
        self.assertIn("prefers-reduced-motion", css)
        self.assertIn(":focus-visible", css)
        for html in self.pages().values():
            self.assertIn('class="skip"', html)
            self.assertEqual(html.count("<h1"), 1)

    def test_central_base_url_config(self):
        import json as _json
        cfg = _json.loads(read("site.config.json"))
        base = cfg["baseUrl"].rstrip("/")
        for html in self.pages().values():
            can = re.search(r'rel="canonical" href="([^"]+)"', html).group(1)
            self.assertTrue(can.startswith(base), can)
            og = re.search(r'property="og:url" content="([^"]+)"', html).group(1)
            self.assertTrue(og.startswith(base), og)
        self.assertIn(base + "/sitemap.xml", read("robots.txt"))
        self.assertIn(base + "/", read("sitemap.xml"))

    def test_concept_photography(self):
        css = read("assets", "images.css")
        self.assertGreaterEqual(css.count("data:image/jpeg;base64,"), 11)
        for cls in ["img-hero", "img-occ-everyday", "img-occ-festive", "img-occ-modest",
                    "img-occ-bridal", "img-prod-maroon", "img-prod-blush", "img-prod-noir", "img-prod-ivory"]:
            self.assertIn("." + cls, css)
        self.assertIn("img-hero", self.pages()[""])

    def test_page_weight(self):
        for r in ROUTES:
            self.assertLess(os.path.getsize(os.path.join(ROOT, r, "index.html")), 80 * 1024, r)

if __name__ == "__main__":
    unittest.main()
