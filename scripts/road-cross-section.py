"""Unshipped crossfall/cut-fill review. Coordinates, widths and height are in metres.

These analytic sections do not alter the existing terrain, bridge or road mesh.
They are useful precisely because they identify where simply lifting a ribbon or
moving its vertices cannot repair the existing terrain collision.
"""
from dataclasses import asdict, dataclass
from math import hypot, isfinite

@dataclass(frozen=True)
class RoadSection:
    design_review_required: bool
    centre_deck_m: float
    field_crossfall_percent: float
    design_crossfall_percent: float
    left_cut_m: float
    right_cut_m: float
    left_fill_m: float
    right_fill_m: float
    tie_out_left_m: float | None
    tie_out_right_m: float | None

def assess_road_section(x, y, tangent, width, height, *, grade='surface', max_crossfall_pct=4.0,
                        clearance_m=.15, max_tie_out_m=10.0):
    # Leave grade-separated infrastructure and building passages to their authored sections.
    if grade != 'surface':
        return None
    tx, ty = tangent
    ln = hypot(tx, ty)
    if ln < .001 or not all(isfinite(a) for a in (x,y,tx,ty,width)) or not 0 < width <= 55:
        raise ValueError('invalid road location or width')
    nx, ny = -ty/ln, tx/ln
    def z(d):
        return height(x+d*nx,y+d*ny)
    offs = tuple(width*q/4 for q in (-2,-1,0,1,2))
    natural = [z(d) for d in offs]
    if not all(map(isfinite,natural)):
        raise ValueError('missing sample from terrain')
    edge_diff = (natural[-1]-natural[0])/width
    limit = max_crossfall_pct/100
    slope = max(-limit,min(limit,edge_diff))
    # Equal weighting at centre, shoulders and halfway reduces displacement
    # without hiding excavation by jacking the whole carriageway above terrain.
    centre = sum(h-slope*d for d,h in zip(offs,natural))/len(offs)+clearance_m
    residuals = [centre+slope*d-h for d,h in zip(offs,natural)]
    def tie(side):
        half = side*width/2
        edge = centre+slope*half
        gap = edge-z(half)
        tangent=2/3 if gap > 0 else 1.0  # review slopes: fill 1V:1.5H / cut 1V:1H
        sign=1 if gap > 0 else -1
        if abs(gap)<.001:return 0.0
        for i in range(1,int(max_tie_out_m/.25)+1):
            d=i*.25
            if sign*(edge-sign*tangent*d-z(half+side*d))<=0:return d
        return None
    a,b=tie(-1),tie(1)
    return RoadSection(
        design_review_required=max(map(abs,residuals))>.35 or a is None or b is None,
        centre_deck_m=centre,field_crossfall_percent=100*edge_diff,
        design_crossfall_percent=100*slope,left_cut_m=max(0,-residuals[0]),
        right_cut_m=max(0,-residuals[-1]),left_fill_m=max(0,residuals[0]),
        right_fill_m=max(0,residuals[-1]),tie_out_left_m=a,tie_out_right_m=b)
