"""Portable SFD/BMD export: plain CSV and self-contained SVG."""
import csv
from pathlib import Path
from .beams import Beam


def write_csv(beam: Beam, path: str | Path, *, samples: int = 101) -> None:
    """Write x (m), shear (N), moment (N·m); repeat x at shear jumps."""
    points = beam.diagram(samples)
    with Path(path).open("w",encoding="utf-8",newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["x_m","shear_N","moment_Nm"])
        writer.writerows((p.x,p.shear,p.moment) for p in points)


def write_svg(beam: Beam, path: str | Path, *, samples: int = 301) -> None:
    """Export standalone SFD/BMD in kN and kN·m for display and reports."""
    points = beam.diagram(samples)
    width, height = 920, 590
    left, right = 108, 858
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
           '<title id="title">Shear force and bending moment diagrams</title>',
           '<desc id="desc">Two engineering charts with positions in metres, shear in kilonewtons and moment in kilonewton metres.</desc>',
           '<rect width="100%" height="100%" fill="#ffffff"/>',
           '<g font-family="Arial, sans-serif" fill="#162d39">',
           '<text x="42" y="42" font-size="24" font-weight="bold">OpenMech | Beam analysis</text>',
           f'<text x="42" y="65" font-size="13" fill="#526b75">Simply supported · span {beam.length:.5g} m</text>']
    for label, attr, top, color in (("Shear force V (kN)","shear",105,"#0c8391"),
                                     ("Bending moment M (kN·m)","moment",356,"#b56735")):
        values = [getattr(p,attr)/1000 for p in points]
        low, high = min(0,min(values)), max(0,max(values))
        if low == high:
            low,high = -1,1
        pad = (high-low)*0.13
        low,high = low-pad,high+pad
        bottom = top+175
        xf = lambda x: left+(right-left)*x/beam.length
        yf = lambda y: bottom-(bottom-top)*(y-low)/(high-low)
        svg.append(f'<text x="42" y="{top-12}" font-size="16" font-weight="bold">{label}</text>')
        for i in range(6):
            x = beam.length*i/5
            px = xf(x)
            svg.extend([f'<line x1="{px:.2f}" y1="{top}" x2="{px:.2f}" y2="{bottom}" stroke="#e2e9eb"/>',
                        f'<text x="{px:.2f}" y="{bottom+19}" font-size="12" text-anchor="middle">{x:.4g}</text>'])
        for i in range(5):
            tick = low+(high-low)*i/4
            py = yf(tick)
            svg.extend([f'<line x1="{left}" y1="{py:.2f}" x2="{right}" y2="{py:.2f}" stroke="#e2e9eb"/>',
                        f'<text x="{left-9}" y="{py+4:.2f}" font-size="12" text-anchor="end">{tick:.3g}</text>'])
        zero = yf(0)
        path_points = " ".join(f"{xf(p.x):.2f},{yf(v):.2f}" for p,v in zip(points,values))
        svg.extend([f'<line x1="{left}" y1="{zero:.2f}" x2="{right}" y2="{zero:.2f}" stroke="#78909a" stroke-width="1.5"/>',
                    f'<polygon points="{left},{zero:.2f} {path_points} {right},{zero:.2f}" fill="{color}" fill-opacity=".12"/>',
                    f'<polyline points="{path_points}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"/>',
                    f'<text x="{right}" y="{bottom+36}" text-anchor="end" font-size="12">Position x (m)</text>'])
    svg.append('</g></svg>')
    Path(path).write_text("".join(svg),encoding="utf-8")
