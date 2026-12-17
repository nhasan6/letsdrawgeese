import numpy as np


# ---------------------------------------------------------------------------
# Ramer-Douglas-Peucker line simplification
#
# from https://gist.github.com/adammiller/826148
# Copyright 2002, softSurfer (www.softsurfer.com)
# This code may be freely used and modified for any purpose
# providing that this copyright notice is included with it.
# SoftSurfer makes no warranty for this code, and cannot be held
# liable for any real or imagined damage resulting from its use.
# Users of this code must verify correctness for their application.
# ---------------------------------------------------------------------------

def simplify_line(V: list[list[float]], tolerance: float = 2.0) -> list[list[float]]:
    """V is a polyline [[x1, y1], [x2, y2], ...]; tolerance is the approximation tolerance."""
    tol = tolerance

    def diff(u, v):
        return [u[0] - v[0], u[1] - v[1]]

    def dot(u, v):
        return u[0] * v[0] + u[1] * v[1]

    def norm2(v):
        return v[0] * v[0] + v[1] * v[1]

    def d2(u, v):
        return norm2(diff(u, v))

    def simplify_dp(tol, v, j, k, mk):
        """Douglas-Peucker recursive routine. Marks vertices of v[j..k] to keep in mk."""
        if k <= j + 1:  # nothing to simplify
            return
        maxi = j  # index of vertex farthest from segment S
        maxd2 = 0.0  # squared distance of farthest vertex
        tol2 = tol * tol
        S = [v[j], v[k]]  # segment from v[j] to v[k]
        u = diff(S[1], S[0])  # segment direction vector
        cu = norm2(u)  # segment length squared

        for i in range(j + 1, k):
            w = diff(v[i], S[0])
            cw = dot(w, u)
            if cw <= 0:
                dv2 = d2(v[i], S[0])
            elif cu <= cw:
                dv2 = d2(v[i], S[1])
            else:
                b = cw / cu
                pb = [S[0][0] + b * u[0], S[0][1] + b * u[1]]
                dv2 = d2(v[i], pb)
            if dv2 <= maxd2:
                continue
            maxi = i
            maxd2 = dv2

        if maxd2 > tol2:  # error is worse than the tolerance
            mk[maxi] = 1  # keep the farthest vertex
            simplify_dp(tol, v, j, maxi, mk)
            simplify_dp(tol, v, maxi, k, mk)
        # else the approximation is OK, ignore intermediate vertices

    n = len(V)
    if n == 0:
        return []
    tol2 = tol * tol

    # STAGE 1. Vertex reduction within tolerance of prior vertex cluster
    vt = [V[0]]
    pv = 0
    for i in range(1, n):
        if d2(V[i], V[pv]) < tol2:
            continue
        vt.append(V[i])
        pv = i
    if pv < n - 1:
        vt.append(V[n - 1])  # finish at the end

    # STAGE 2. Douglas-Peucker polyline simplification
    k = len(vt)
    mk = [0] * k
    mk[0] = mk[k - 1] = 1  # mark first and last vertices
    simplify_dp(tol, vt, 0, k - 1, mk)

    # copy marked vertices to the output
    return [vt[i] for i in range(k) if mk[i]]

def simplify_lines(lines: list[list[list[float]]],
                   tolerance: float = 2.0) -> list[list[list[float]]]:
    """Clean wrapper to use the RDP function on many lines."""
    tol = tolerance
    return [simplify_line(line, tol) for line in lines]

# ---------------------------------------------------------------------------
# Stroke-5 conversion
# ---------------------------------------------------------------------------

def _normalize(lines: list[list[list[float]]]) -> list[list[list[float]]]:
    """ Rescales a multi-stroke drawing so that it fits inside a 255 x 255 box anchored to a top left origin (0,0) """
    points = [p for line in lines for p in line] # list of all points in the drawing
    if not points:
        return lines
    max_x, max_y = np.max(points, axis=0) # find the bounding box
    min_x, min_y = np.min(points, axis=0)
    span = max(max_x - min_x, max_y - min_y) # calculates width and height and chooses larger dimension
    scale = 255 / span if span > 0 else 1.0 # value to multiply coordinates by so that the longest side is 255 units long
    min_xy = np.array([min_x, min_y])
    normalized_lines = [ ((np.array(line) - min_xy) * scale).tolist() for line in lines ] # shifts and resizes drawing
    return normalized_lines
    
def lines_to_strokes(raw_data: list[list[list[float]]]) -> list[list[float]]:
    """Convert from polylines to the stroke-5 format that sketch-rnn uses."""
    px, py = 0, 0
    stroke: list[list[float]] = []
    for line in raw_data:
        length = len(line)
        if length > 1:
            for j, p in enumerate(line):
                x, y = p[0], p[1]
                if j == length - 1:
                    poff, pon = 1, 0
                else:
                    poff, pon = 0, 1
                dx = x - px
                dy = y - py
                px, py = x, y
                stroke.append([dx, dy, pon, poff, 0])
    stroke.append([0, 0, 0, 0, 1])
    return stroke[1:]

def to_stroke5(strokes, *, tolerance=2.0, normalize=True) -> list[list[int]]:
    """Converts raw drawing (list of lists of points) to a list of strokes in the stroke-5 format."""
    lines = [s for s in strokes if len(s) > 0] # drop empty strokes
    if not lines:
        raise ValueError("Empty Drawing")

    # quick draw dataset scales drawings so that coordinates are between 0 - 255
    if normalize:
        lines = _normalize(lines)

    lines = simplify_lines(lines, tolerance)
    lines = [[[int(round(x)), int(round(y))] for x, y in line] for line in lines]

    lines = lines_to_strokes(lines)

    if len(lines) <= 1:
        raise ValueError("Drawing has no strokes with 2+ points")
    return lines
