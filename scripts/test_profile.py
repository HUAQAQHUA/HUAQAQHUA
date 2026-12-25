import unittest
from xml.etree import ElementTree as ET

from calendar_svg import route
from profile_update import activity, posts, section


class ProfileTests(unittest.TestCase):
    @staticmethod
    def days(fill):
        return [[dict(date="test", weekday=y, contributionCount=int(fill(x, y)),
                      contributionLevel="FIRST_QUARTILE" if fill(x, y) else "NONE")
                 for y in range(7)] for x in range(53)]

    def test_path(self):
        for rule in [lambda x, y: False, lambda x, y: True, lambda x, y: (x+2*y) % 5 == 2]:
            path = route(self.days(rule))
            self.assertEqual(len(path), len(set(path)))
            self.assertTrue(all(abs(a-c) + abs(b-d) == 1 for (a, b), (c, d) in zip(path, path[1:])))
            self.assertTrue(all((x, y) in path for x in range(53) for y in range(7) if rule(x, y)))

    def test_activity(self):
        weeks = self.days(lambda x, y: x == 52 and y in (1, 3))
        data = {"contributionsCollection": {"contributionCalendar": {
            "weeks": [{"contributionDays": w} for w in weeks]}},
            "starredRepositories": {"totalCount": 8}, "repositories": {"totalCount": 1, "nodes": []}}
        stats, svg = activity(data)
        ET.fromstring(svg)
        self.assertIn("**2** 天", stats)
        self.assertIn("**8** 个项目", stats)
        self.assertIn("bite52_1", svg)

    def test_rss(self):
        xml = """<rss><channel><link>https://example.org</link>
          <item><title>我的第一篇</title><link>https://example.org/posts/one</link></item>
          <item><title>&lt;img&gt; [hi]</title><link>https://example.org/posts/two</link></item>
          <item><title>spam</title><link>https://external.org/</link></item>
          <item><title>ignore</title><link>javascript:bad</link></item></channel></rss>"""
        content = posts(xml.encode())
        self.assertIn("[我的第一篇](https://example.org/posts/one)", content)
        self.assertNotIn("<img>", content)
        self.assertNotIn("spam", content)
        self.assertNotIn("javascript", content)
        self.assertEqual(posts(b"<rss><channel/></rss>"), "")

    def test_markers(self):
        base = "a<!-- posts:start -->\n<!-- posts:end -->b"
        written = section(base, "posts", "new")
        self.assertEqual(section(written, "posts", "new"), written)
        self.assertEqual(section(written, "posts", ""), base)
