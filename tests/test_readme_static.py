import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.render_readme_world import PROJECTS, load_room_projects

ART = Path(__file__).resolve().parents[1] / "assets/pixel-world"


class CanonicalRooms(unittest.TestCase):
    def test_catalogue_names_and_urls_reach_rooms_without_changing_captions(self):
        path = ART.parents[1] / "data/projects.json"
        catalogue = json.loads(path.read_text())
        academic_os = next(
            row for row in catalogue if row["repo"] == "Jerome-Group/academic-os"
        )
        academic_os["name"] = "Academic OS renamed"
        academic_os["url"] = "https://github.com/Jerome-Group/academic-os#readme"
        academic_os["summary"] = "A longer native description."
        catalogue.reverse()
        with tempfile.TemporaryDirectory() as directory:
            changed = Path(directory) / "projects.json"
            changed.write_text(json.dumps(catalogue))
            rooms = load_room_projects(changed)
        self.assertEqual([row[0] for row in rooms], ["ntulearn", "academic-os"])
        self.assertEqual(
            rooms[-1],
            (
                "academic-os",
                "Academic OS renamed",
                "Sources, tasks and freshness.",
                "https://github.com/Jerome-Group/academic-os#readme",
                2,
            ),
        )
        self.assertEqual(len(rooms), len(catalogue))

    def test_catalogue_selection_change_requires_deliberate_room_update(self):
        catalogue = json.loads((ART.parents[1] / "data/projects.json").read_text())
        for replacement in ("another-project", "clarifold", "doomsday-protocol"):
            with (
                self.subTest(replacement=replacement),
                tempfile.TemporaryDirectory() as directory,
            ):
                catalogue[0]["repo"] = f"Jerome-Group/{replacement}"
                changed = Path(directory) / "projects.json"
                changed.write_text(json.dumps(catalogue))
                with self.assertRaises(ValueError):
                    load_room_projects(changed)


class LinkedRooms(unittest.TestCase):
    def test_every_project_has_a_native_view_in_each_master(self):
        for size in ("wide", "mobile"):
            for motion in ("still", "ambient"):
                root = ET.parse(ART / f"full-{size}-{motion}.svg").getroot()
                views = {
                    node.get("id") for node in root.iter() if node.tag.endswith("view")
                }
                self.assertEqual(views, {"hero", "ntulearn", "academic-os"})

    def test_mobile_descriptions_fit_at_least_23_source_pixels(self):
        import re
        from textwrap import wrap

        from scripts.profile_style import face

        root = ET.parse(ART / "full-mobile-still.svg").getroot()
        groups = [n for n in root.iter() if n.get("data-bounds")]
        units = face("body")[0]["head"].unitsPerEm
        for _, _, description, _, row in PROJECTS:
            top = row * 155
            line_length = 23
            self.assertLessEqual(len(wrap(description, line_length)), 2)
            for line in wrap(description, line_length):
                matches = [
                    n
                    for n in groups
                    if n.get("aria-label") == line
                    and top <= float(n.get("data-bounds").split()[1]) < top + 155
                ]
                self.assertEqual(len(matches), 1, line)
                node = matches[0]
                bounds = list(map(float, node.get("data-bounds").split()))
                self.assertLess(bounds[3], top + 142)
                transform = next(child for child in node if child.get("transform")).get(
                    "transform"
                )
                scale = float(re.search(r"scale\(([-.0-9]+)", transform).group(1))
                self.assertGreaterEqual(scale * units, 22.99)

    def test_desktop_scene_and_captions_fit_without_cropping(self):
        import re
        from textwrap import wrap

        from scripts.profile_style import face

        root = ET.parse(ART / "full-wide-still.svg").getroot()
        self.assertEqual(root.get("height"), "135")
        image = next(n for n in root.iter() if n.get("id") == "scene-art")
        self.assertEqual((image.get("width"), image.get("height")), ("900", "1350"))
        scene = next(n for n in root.iter() if n.get("href") == "#scene-art")
        self.assertEqual(scene.get("transform"), "translate(0 0) scale(1.0)")
        groups = [n for n in root.iter() if n.get("data-bounds")]
        units = face("body")[0]["head"].unitsPerEm
        for _, _, description, _, row in PROJECTS:
            top = row * 135
            for line in wrap(description, 40):
                matches = [
                    n
                    for n in groups
                    if n.get("aria-label") == line
                    and top <= float(n.get("data-bounds").split()[1]) < top + 135
                ]
                self.assertEqual(len(matches), 1, line)
                node = matches[0]
                self.assertLess(float(node.get("data-bounds").split()[3]), top + 135)
                transform = next(child for child in node if child.get("transform")).get(
                    "transform"
                )
                scale = float(re.search(r"scale\(([-.0-9]+)", transform).group(1))
                self.assertGreaterEqual(scale * units, 22.99)

    def test_still_masters_have_no_animation(self):
        for size in ("wide", "mobile"):
            data = (ART / f"full-{size}-still.svg").read_text()
            self.assertNotIn("<style>", data)
            self.assertNotIn("<animate", data)


if __name__ == "__main__":
    unittest.main()
