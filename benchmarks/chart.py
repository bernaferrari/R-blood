"""Render the README chart from the recorded paired benchmark samples."""

import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "results.json").read_text())
labels = ["Start and print 1", "Fit once", "Fit 1,000 times"]
series = [("Blood", "#ff645b"), ("GNU R", "#ffeada")]
ink, muted = "#fff4e5", "#d9b9bf"
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="474" '
    'viewBox="0 0 1040 474" role="img" aria-labelledby="title" '
    'font-family="Arial, Helvetica, sans-serif">',
    '<title id="title">Median CPU time per process in milliseconds</title>',
    '<rect width="1040" height="474" fill="#250c19"/>',
]


def text(x, y, value, size=22, color=ink, weight=400, anchor="start"):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
               f'font-weight="{weight}" text-anchor="{anchor}">{value}</text>')


text(38, 53, "Median CPU time", 32, weight=700)
text(38, 87, f'{data["cpu"]}  ·  {data["runs"]} runs per workload', 20, muted)
for x, label, color in [(635, "R in Blood", series[0][1]), (823, "GNU R 4.6.2", series[1][1])]:
    svg.append(f'<circle cx="{x}" cy="53" r="9" fill="{color}"/>')
    text(x + 19, 61, label, 22, color, 600)

# Keep one zero baseline across workloads, including process startup.
for ms in range(0, 301, 50):
    x = 256 + ms * 2.1
    svg.append(f'<path d="M{x} 122V410" stroke="#482634" stroke-width="1.5"/>')
    text(x, 446, str(ms), 19, muted, anchor="middle")
text(923, 446, "ms", 19, muted)

for row, (label, case) in enumerate(zip(labels, data["cases"], strict=True)):
    y = 165 + row * 101
    text(38, y + 8, label, 23, ink, 600)
    for i, (name, color) in enumerate(series):
        samples = case["samples"][name]
        assert len(samples) == data["runs"]
        value = median(sample["cpu_ms"] for sample in samples)
        if not 0 <= value <= 300:
            raise ValueError("Adjust the common axis to fit the new measurements")
        width = 2.1 * value
        top = y - 29 + i * 34
        svg.append(f'<rect x="256" y="{top}" width="{width:.3f}" '
                   f'height="24" fill="{color}"/>')
        svg.append(f'<rect x="{264 + width:.2f}" y="{top - 2}" '
                   'width="100" height="28" fill="#250c19"/>')
        text(round(270 + width, 2), top + 20, f"{value:.1f} ms", 22, color, 600)

svg.append("</svg>")
(HERE / "cpu.svg").write_text("\n".join(svg) + "\n")
