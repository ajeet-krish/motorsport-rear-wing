#!/usr/bin/env python3
"""Elevate a Gmsh v4.1 linear T4/T3 mesh to quadratic T10/T6 elements."""
import sys
from pathlib import Path


def parse_msh(path: Path):
    lines = path.read_text().splitlines()
    out = {"header": [], "physical": [], "entities": [], "nodes": {}, "tris": [], "tets": []}
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].strip()
        if line == "$MeshFormat":
            j = i + 1
            while lines[j].strip() != "$EndMeshFormat":
                out["header"].append(lines[j]); j += 1
            i = j + 1
        elif line == "$PhysicalNames":
            j = i + 1
            while lines[j].strip() != "$EndPhysicalNames":
                out["physical"].append(lines[j]); j += 1
            i = j + 1
        elif line == "$Entities":
            j = i + 1
            while lines[j].strip() != "$EndEntities":
                out["entities"].append(lines[j]); j += 1
            i = j + 1
        elif line == "$Nodes":
            hdr = lines[i + 1].split()
            nb = int(hdr[0]); j = i + 2
            for _ in range(nb):
                b = lines[j].split(); param = int(b[2]); cnt = int(b[3]); j += 1
                tags = []
                while len(tags) < cnt:
                    tags.extend(int(x) for x in lines[j].split()); j += 1
                for k in range(cnt):
                    xyz = [float(x) for x in lines[j + k].split()[:3]]
                    out["nodes"][tags[k]] = xyz
                j += cnt
            i = j
            while lines[i].strip() != "$EndNodes":
                i += 1
            i += 1
        elif line == "$Elements":
            hdr = lines[i + 1].split()
            nb = int(hdr[0]); j = i + 2
            for _ in range(nb):
                b = lines[j].split()
                edim, etag, etype, cnt = int(b[0]), int(b[1]), int(b[2]), int(b[3])
                j += 1
                for k in range(cnt):
                    parts = [int(x) for x in lines[j + k].split()]
                    conn = parts[1:]
                    if etype == 2:
                        out["tris"].append((edim, etag, conn[:3]))
                    elif etype == 4:
                        out["tets"].append((edim, etag, conn[:4]))
                j += cnt
            i = j
            while lines[i].strip() != "$EndElements":
                i += 1
            i += 1
        else:
            i += 1
    return out


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    m = parse_msh(src)
    nodes = dict(m["nodes"])
    # Drop degenerate sliver tets/triangles from the refined mesh and renumber.
    import numpy as _np
    kept_tets = []
    for edim, etag, c in m["tets"]:
        p = _np.array([nodes[x] for x in c])
        vol = abs(_np.linalg.det(_np.array([p[1] - p[0], p[2] - p[0], p[3] - p[0]]))) / 6.0
        if vol > 1e-10:
            kept_tets.append((edim, etag, c))
    used = set()
    for _, _, c in kept_tets:
        used.update(c)
    kept_tris = []
    for edim, etag, c in m["tris"]:
        p = _np.array([nodes[x] for x in c])
        area = 0.5 * _np.linalg.norm(_np.cross(p[1] - p[0], p[2] - p[0]))
        if area > 1e-12 and all(x in used for x in c):
            kept_tris.append((edim, etag, c))
    old_sorted = sorted(used)
    remap = {old: i + 1 for i, old in enumerate(old_sorted)}
    nodes = {remap[old]: nodes[old] for old in old_sorted}
    m["tets"] = [(d, e, [remap[x] for x in c]) for d, e, c in kept_tets]
    m["tris"] = [(d, e, [remap[x] for x in c]) for d, e, c in kept_tris]
    next_tag = len(nodes) + 1
    edge_node = {}

    def mid(a, b):
        nonlocal next_tag
        key = (a, b) if a < b else (b, a)
        if key not in edge_node:
            pa, pb = nodes[a], nodes[b]
            nodes[next_tag] = [0.5 * (pa[d] + pb[d]) for d in range(3)]
            edge_node[key] = next_tag
            next_tag += 1
        return edge_node[key]

    tets10 = []
    for edim, etag, c in m["tets"]:
        a, b, c2, d = c
        tets10.append((edim, etag, [a, b, c2, d, mid(a, b), mid(b, c2), mid(c2, a),
                                    mid(a, d), mid(c2, d), mid(b, d)]))
    tris6 = []
    for edim, etag, c in m["tris"]:
        a, b, c2 = c
        # Only keep boundary faces whose three edges belong to kept T10 tets;
        # this avoids orphan mid-edge nodes with zero stiffness rows.
        keys = [tuple(sorted((a, b))), tuple(sorted((b, c2))), tuple(sorted((c2, a)))]
        if not all(k in edge_node for k in keys):
            continue
        tris6.append((edim, etag, [a, b, c2, edge_node[keys[0]], edge_node[keys[1]], edge_node[keys[2]]]))

    out = ["$MeshFormat"] + m["header"] + ["$EndMeshFormat", "$PhysicalNames"] + m["physical"] + ["$EndPhysicalNames", "$Entities"] + m["entities"] + ["$EndEntities"]
    out.append("$Nodes")
    out.append(f"1 {len(nodes)} 1 {len(nodes)}")
    out.append(f"3 1 0 {len(nodes)}")
    out.append(" ".join(str(t) for t in sorted(nodes)))
    for t in sorted(nodes):
        xyz = nodes[t]
        out.append(f"{xyz[0]:.12g} {xyz[1]:.12g} {xyz[2]:.12g}")
    out.append("$EndNodes")
    out.append("$Elements")
    out.append(f"2 {len(tris6) + len(tets10)} 1 {len(tris6) + len(tets10)}")
    # surface block
    dim_s, tag_s = tris6[0][0], tris6[0][1]
    out.append(f"{dim_s} {tag_s} 9 {len(tris6)}")
    for eidx, (_, _, c) in enumerate(tris6, start=1):
        out.append(f"{eidx} " + " ".join(str(x) for x in c))
    dim_v, tag_v = tets10[0][0], tets10[0][1]
    out.append(f"{dim_v} {tag_v} 11 {len(tets10)}")
    for eidx, (_, _, c) in enumerate(tets10, start=len(tris6) + 1):
        out.append(f"{eidx} " + " ".join(str(x) for x in c))
    out.append("$EndElements")
    dst.write_text("\n".join(out) + "\n")
    print(f"Wrote {dst}: {len(nodes)} nodes, {len(tets10)} T10, {len(tris6)} T6, {dst.stat().st_size/1e6:.1f} MB")


if __name__ == "__main__":
    main()
