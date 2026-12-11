"""Exercise native composition and caption diagnostics without a network or renderer."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/drawio_file.py"
sys.path.insert(0, str(CLI.parent))
from native_components import add_component


class VisualReviewTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "example.drawio"
        self.model = ET.Element("mxGraphModel")
        self.root = ET.SubElement(self.model, "root")
        ET.SubElement(self.root, "mxCell", id="0")
        ET.SubElement(self.root, "mxCell", id="1", parent="0")

    def run_cli(self, *args):
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(CLI), *map(str, args)],
            capture_output=True, text=True, timeout=30, check=True,
        )
        return json.loads(result.stdout)["result"]

    def connect(self, start, end):
        edge = ET.SubElement(
            self.root, "mxCell", edge="1", id=start + "-to-" + end,
            parent="1", source=start, target=end,
            style="exitX=1;exitY=0.5;entryX=0;entryY=0.5;edgeStyle=none;",
        )
        ET.SubElement(edge, "mxGeometry", relative="1", **{"as": "geometry"})

    def box(self, name, x, style="rounded=1;", parent="1", width="180", height="70"):
        box = ET.SubElement(self.root, "mxCell", vertex="1", id=name,
                            parent=parent, value=name, style=style)
        ET.SubElement(box, "mxGeometry", x=str(x), y="10", width=width,
                      height=height, **{"as": "geometry"})
        return box

    def layout(self, *args):
        ET.ElementTree(self.model).write(self.path, encoding="utf-8")
        return self.run_cli("check-layout", self.path, *args)

    def test_clean_layout_can_still_be_a_text_only_flow(self):
        self.box("receive", 20)
        self.box("process", 315)
        self.connect("receive", "process")
        result = self.layout()
        self.assertEqual(result["status"], "clear")
        self.assertEqual(result["possibleTextOnlyPageIndexes"], [0])
        review = result["qaPlan"]["pages"][0]["visualReview"]
        self.assertEqual(review["finding"], "text_only_risk")
        self.assertEqual(review["examples"], [
            {"edge": "receive-to-process", "source": "receive", "target": "process"}
        ])

    def test_caption_shells_on_both_sides_of_a_decision(self):
        self.box("receive", 20, "shape=note;")
        self.box("gate", 300, "rhombus;")
        self.box("save", 620, "shape=cylinder3;")
        self.connect("receive", "gate")
        self.connect("gate", "save")
        review = self.layout()["qaPlan"]["pages"][0]["visualReview"]
        self.assertEqual(review["finding"], "text_only_risk")
        self.assertEqual(review["possibleTextOnlyNodes"], ["receive", "save"])

    def test_one_illustration_does_not_hide_decorated_text_cards(self):
        add_component(self.root, "message", "event", 0, 0, caption="Ticket")
        for x, name in [(320, "enqueue"), (600, "save")]:
            self.box(name, x, "group;").set("value", "")
            self.box(name + "-background", 0, "rounded=1;", name, "180", "60").set("value", "")
            self.box(name + "-badge", 3, "ellipse;", name, "22", "22")
            self.box(name + "-text", 30, "text;", name, "140", "32")
        self.connect("event", "enqueue")
        self.connect("enqueue", "save")
        review = self.layout("--verbose")["qaPlan"]["pages"][0]["visualReview"]
        self.assertEqual(review["finding"], "inspect_pairs")
        self.assertEqual(review["possibleTextOnlyNodes"], ["enqueue", "save"])

    def test_unlinked_panels_do_not_invent_edges_or_include_hidden_cells(self):
        self.box("first", 30)
        self.box("second", 350)
        self.box("hidden", 650).set("visible", "0")
        review = self.layout()["qaPlan"]["pages"][0]["visualReview"]
        self.assertEqual(review["finding"], "text_only_risk")
        self.assertEqual(review["possibleTextOnlyNodes"], ["first", "second"])
        self.assertEqual(review["pairCount"], 0)

    def test_decision_and_formal_lifelines_are_not_caption_cards(self):
        self.box("gate", 0, "rhombus;")
        self.box("participant", 300, "shape=umlLifeline;")
        self.connect("gate", "participant")
        review = self.layout()["qaPlan"]["pages"][0]["visualReview"]
        self.assertEqual(review["nodeCount"], 0)
        self.assertEqual(review["finding"], "inspect_render")

    def test_copy_starters_twice_with_independent_ids_and_relative_geometry(self):
        for index, asset in enumerate(sorted((ROOT / "assets/components").glob("*.drawio"))):
            for copy in ("a", "b"):
                name = f"{copy}-{asset.stem}"
                cells = add_component(self.root, asset.stem, name, index * 320,
                                      0 if copy == "a" else 280, caption="A & B")
                self.assertEqual(cells["caption"].get("parent"), name)
                self.assertEqual(cells["caption"].get("value"), "A &amp; B")
                self.assertEqual(cells["component"].find("mxGeometry").get("x"), str(index * 320))
        self.connect("a-message", "b-queue")
        before = ET.tostring(self.model)
        self.assertEqual(self.layout()["qaPlan"]["pages"][0]["visualReview"]["nodeCount"], 0)
        topology = self.run_cli("check-topology", self.path, "--expect-edge", "a-message", "b-queue")
        self.assertEqual(topology["status"], "clear")
        with self.assertRaises(ValueError):
            add_component(self.root, "message", "a-message", 0, 0, caption="Duplicate")
        with self.assertRaises(ValueError):
            add_component(self.root, "document", "field", 0, 0, caption="Invalid", labels={"bad": "x"})
        self.assertEqual(before, ET.tostring(self.model))

    def test_visual_review_is_opt_in_and_preserves_native_source(self):
        self.box("report", 0)
        ET.ElementTree(self.model).write(self.path)
        original = self.path.read_bytes()
        for mode, flags in [("qa", ["--visual-review"]), ("normal", [])]:
            output = self.path.with_suffix("." + mode + ".html")
            result = self.run_cli("preview", self.path, *flags, "--output", output)
            self.assertEqual(result["visualReview"], mode == "qa")
            self.assertEqual('id="show-labels"' in output.read_text(), mode == "qa")
        self.assertEqual(original, self.path.read_bytes())


if __name__ == "__main__":
    unittest.main()
