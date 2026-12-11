import base64
from pathlib import Path
from textwrap import wrap

from scripts.profile_style import svg, text
from scripts.repo_pulse import load_projects

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/pixel-world"
ROOMS = {
    "Jerome-Group/ntulearn": (1, "Course pages and original attachments."),
    "Jerome-Group/academic-os": (2, "Sources, tasks and freshness."),
    "jerome-queck/emmy": (4, "ChatGPT Dot operating kit."),
}


def load_room_projects(path=ROOT / "data/projects.json"):
    catalogue = {project["repo"].casefold(): project for project in load_projects(path)}
    if catalogue.keys() != {repo.casefold() for repo in ROOMS}:
        raise ValueError("Workshop rooms must match the selected project catalogue")
    rooms = []
    for repo, (row, caption) in ROOMS.items():
        project = catalogue[repo.casefold()]
        rooms.append(
            (
                project["repo"].split("/")[1],
                project["name"],
                caption,
                project["url"],
                row,
            )
        )
    return rooms


PROJECTS = load_room_projects()


def master(mobile, motion):
    width, height = (480, 155) if mobile else (900, 135)
    image = base64.b64encode((OUT / "workshop.jpg").read_bytes()).decode("ascii")
    # Keep the existing artwork scale and room crops.
    art_height = 10 * height
    art_width = art_height * 2 / 3
    art_x = min(0, width * 0.72 - art_width * 420 / 1024)
    art = f'<defs><image id="scene-art" width="900" height="1350" href="data:image/jpeg;base64,{image}"/></defs>'
    art += f'<use href="#scene-art" transform="translate({art_x} 0) scale({art_width / 900})"/>'
    body = [
        f'<rect width="{width}" height="{art_height}" fill="#211b29"/>',
        art,
        f'<path d="M12 14h{width * 0.64}v{height - 28}H12z" fill="#1b1725" fill-opacity=".78"/>',
        text(
            "Jerome Queck",
            25,
            58 if mobile else 53,
            42 if mobile else 48,
            "display",
            max_width=width * 0.62,
        ),
        text(
            "Things I make", 27, 123 if mobile else 110, 23 if mobile else 27, "display"
        ),
    ]
    views = [f'<view id="hero" viewBox="0 0 {width} {height}"/>']
    for slug, name, description, _, row in PROJECTS:
        y = row * height
        narrow = row == 4
        panel_x = width * 0.05 if narrow else 12
        panel_width = width * ((0.44 if mobile else 0.33) if narrow else 0.64)
        label_x = panel_x + 13
        views.append(f'<view id="{slug}" viewBox="0 {y} {width} {height}"/>')
        body += [
            f'<path d="M{panel_x} {y + 5}h{panel_width}v{height - 10}H{panel_x}z" fill="#1c1722" fill-opacity=".82"/>',
            text(
                name,
                label_x,
                y + (47 if mobile else 52),
                31 if mobile else 42,
                "display",
                max_width=panel_width - 26,
                minimum=23 if mobile else None,
            ),
        ]
        for index, line in enumerate(
            wrap(description, 17 if narrow else 23 if mobile else 40)
        ):
            body.append(
                text(
                    line,
                    label_x,
                    y + (76 if mobile else 88) + index * 29,
                    25,
                    "body",
                    max_width=panel_width - 26,
                    minimum=23 if mobile else 18,
                )
            )
    if motion == "ambient":
        body.append(
            "<style>@keyframes glow{0%,100%{opacity:.15}50%{opacity:.8}}.glow{animation:glow 4s ease-in-out infinite}</style>"
        )
    for lantern_x, lantern_y in ((420, 300), (380, 515), (745, 1110), (287, 1020)):
        x = art_x + art_width * lantern_x / 1024
        y = art_height * lantern_y / 1536
        body.append(
            f'<circle class="glow" cx="{x:.2f}" cy="{y:.2f}" r="{5 if mobile else 8}" opacity=".15" fill="#ffe9a8"/>'
        )
    document = svg(
        width,
        height,
        "".join(body),
        "Jerome Queck’s midnight workshop",
        background="#211b29",
    )
    return document.replace("<defs>", "".join(views) + "<defs>", 1)


def generate():
    for mobile, suffix in ((False, "wide"), (True, "mobile")):
        for motion in ("ambient", "still"):
            (OUT / f"full-{suffix}-{motion}.svg").write_text(master(mobile, motion))


if __name__ == "__main__":
    generate()
