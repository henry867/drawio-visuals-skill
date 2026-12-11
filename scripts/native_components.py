"""Copy a bundled native object into a new Draw.io XML root for further editing."""

import html
from pathlib import Path
import xml.etree.ElementTree as ET


COMPONENTS = Path(__file__).resolve().parents[1] / "assets" / "components"


def add_component(root, name, instance_id, x, y, *, caption, labels=None, parent="1"):
    """Append editable cells. Return the inner mxCells keyed by their original IDs.

    Labels are plain text. Coordinates move the group without scaling its children.
    The caller owns content, state, routing, and verification of the resulting scene.
    """
    if name not in {asset.stem for asset in COMPONENTS.glob("*.drawio")}:
        raise ValueError(f"Unknown bundled component: {name}")
    existing = {element.get("id") for element in root}
    if not instance_id or parent not in existing:
        raise ValueError("Supply an instance ID and an existing parent layer or group.")

    # Bundled starters contain one group, its descendants and the two model roots.
    source = ET.parse(COMPONENTS / f"{name}.drawio").find("./diagram/mxGraphModel/root")
    elements = {item.get("id"): item for item in source if item.get("id") not in ("0", "1")}
    ids = {key: f"{instance_id}-{key}" for key in elements}
    ids["component"] = instance_id
    conflicts = existing.intersection(ids.values())
    if conflicts:
        raise ValueError(f"Duplicate diagram IDs: {sorted(conflicts)}")

    replacements = {**(labels or {}), "caption": caption}
    unknown = replacements.keys() - elements.keys()
    if unknown:
        raise ValueError(f"Unknown component fields: {sorted(unknown)}")

    cells = {}
    for key, outer in elements.items():
        cell = outer if outer.tag == "mxCell" else outer.find("mxCell")
        cells[key] = cell
        outer.set("id", ids[key])
        if "id" in cell.attrib:
            cell.set("id", ids[key])
        outer.attrib.pop("tooltip", None)
        if key == "component":
            cell.set("parent", parent)
            cell.find("mxGeometry").attrib.update(x=str(x), y=str(y))
        else:
            cell.set("parent", ids[cell.get("parent")])
        for endpoint in ("source", "target"):
            if endpoint in cell.attrib:
                cell.set(endpoint, ids[cell.get(endpoint)])
        if key in replacements:
            value = replacements[key]
            if "html=1" in cell.get("style", "").split(";"):
                value = html.escape(value, quote=False).replace("\n", "<br>")
            outer.set("value" if outer is cell else "label", value)
    root.extend(elements.values())
    return cells
