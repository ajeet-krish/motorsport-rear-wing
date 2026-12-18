#!/usr/bin/env python3
"""Build a full-span Tet10 .msh by mirroring a half-span (Y >= 0) Gmsh mesh."""

import sys
from pathlib import Path


def read_msh(path: Path):
    lines = path.read_text().splitlines()
    i = 0
    nodes = []
    tets = []
    n = len(lines)
    while i < n:
        line = lines[i].strip()
        if line == "$Nodes":
            i += 1
            num_blocks = int(lines[i].split()[0])
            i += 1
            for _ in range(num_blocks):
                b = lines[i].split()
                param, count = int(b[2]), int(b[3])
                i += 1
                tags = []
                while len(tags) < count:
                    tags.extend(int(x) for x in lines[i].split())
                    i += 1
                for k in range(count):
                    parts = lines[i + k].split()
                    nodes.append(
                        (tags[k], [float(parts[0]), float(parts[1]), float(parts[2])])
                    )
                i += count
        elif line == "$Elements":
            i += 1
            num_blocks = int(lines[i].split()[0])
            i += 1
            for _ in range(num_blocks):
                b = lines[i].split()
                etype, count = int(b[2]), int(b[3])
                i += 1
                for k in range(count):
                    parts = [int(x) for x in lines[i + k].split()]
                    if etype == 11:
                        tets.append(parts[1:11])
                i += count
        i += 1
    return nodes, tets


def main():
    if len(sys.argv) != 3:
        print("Usage: make_full_span_msh.py <half.msh> <full.msh>")
        sys.exit(1)
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    nodes, tets = read_msh(src)
    old_to_idx = {tag: i for i, (tag, _) in enumerate(nodes)}
    full_coords = [[xyz[0], xyz[1], xyz[2]] for _, xyz in nodes]
    mirror_idx = {}
    eps = 1e-9
    for i, (_, xyz) in enumerate(nodes):
        if abs(xyz[1]) > eps:
            mirror_idx[i] = len(full_coords)
            full_coords.append([xyz[0], -xyz[1], xyz[2]])

    full_tets = []
    for tet in tets:
        idxs = [old_to_idx[t] for t in tet]
        full_tets.append([i + 1 for i in idxs])
    for tet in tets:
        idxs = [old_to_idx[t] for t in tet]
        full_tets.append([(mirror_idx[i] if i in mirror_idx else i) + 1 for i in idxs])

    out = ["$MeshFormat", "4.1 0 8", "$EndMeshFormat", "$Nodes"]
    out.append(f"1 {len(full_coords)} 1 {len(full_coords)}")
    out.append(f"3 1 0 {len(full_coords)}")
    out.append(" ".join(str(i + 1) for i in range(len(full_coords))))
    for xyz in full_coords:
        out.append(f"{xyz[0]:.12g} {xyz[1]:.12g} {xyz[2]:.12g}")
    out.append("$EndNodes")
    out.append("$Elements")
    out.append(f"1 {len(full_tets)} 1 {len(full_tets)}")
    out.append(f"3 1 11 {len(full_tets)}")
    for eidx, tet in enumerate(full_tets):
        out.append(f"{eidx + 1} " + " ".join(str(n) for n in tet))
    out.append("$EndElements")
    dst.write_text("\n".join(out) + "\n")
    print(
        f"Half nodes={len(nodes)}, full nodes={len(full_coords)}, full tets={len(full_tets)}"
    )
    print(f"Wrote {dst} ({dst.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
