"""Build OpenFOAM wind-tunnel cases (one per STL) from OpenFOAM's motorBike tutorial.

Run (plain python3):  python tools/wind/case.py <work_dir> [names...]   (names = only those STLs)
Expects <work_dir>/template (a copy of $FOAM_TUTORIALS/incompressible/simpleFoam/motorBike)
and <work_dir>/stl/*.stl from shapes.py. Makes <work_dir>/<name>/ for each STL, ready for ./Allrun.
Setup: 65 mph (29.06 m/s) air, road moving at the same speed, k-omega SST, 800 steps, 16 cores.
Drag is reported with Aref = 1 m2, so Cd*A is the "drag area" in m2 and comparable across cases.
Rough comparison tool, not a validated wind tunnel.
"""
import re, shutil, sys
from pathlib import Path

WORK = Path(sys.argv[1]); TPL = WORK / "template"
U = 29.06            # 65 mph in m/s
CORES = 16

def edit(path, *subs):
    t = path.read_text()
    for a, b in subs:
        n = len(re.findall(a, t, flags=re.S))
        if n == 0: raise SystemExit(f"pattern not found in {path.name}: {a}")
        t = re.sub(a, b, t, flags=re.S)
    path.write_text(t)

NAMES = sys.argv[2:]
for stl in sorted((WORK / "stl").glob("*.stl")):
    if NAMES and stl.stem not in NAMES: continue
    case = WORK / stl.stem
    if case.exists(): shutil.rmtree(case)
    shutil.copytree(TPL, case)
    (case / "constant" / "triSurface").mkdir(parents=True, exist_ok=True)
    shutil.copy(stl, case / "constant" / "triSurface" / "vehicle.stl")
    s = case / "system"
    edit(case / "0.orig" / "include" / "initialConditions", (r"flowVelocity\s+\(20 0 0\);", f"flowVelocity         ({U} 0 0);"))
    edit(s / "surfaceFeatureExtractDict", (r"motorBike\.obj", "vehicle.stl"))
    edit(s / "blockMeshDict",
         (r"vertices\s*\(.*?\);", "vertices\n(\n    (-8 -8 0)\n    (36 -8 0)\n    (36 8 0)\n    (-8 8 0)\n"
                                  "    (-8 -8 9)\n    (36 -8 9)\n    (36 8 9)\n    (-8 8 9)\n);"),
         (r"\(20 8 8\)", "(88 32 18)"))
    edit(s / "snappyHexMeshDict",
         (r"motorBike\.obj(\s*\{\s*type triSurfaceMesh;)", r"vehicle.stl\1"),
         (r'file "motorBike\.eMesh";\s*level 6;', 'file "vehicle.eMesh";\n            level 5;'),
         (r"level \(5 6\);", "level (4 5);"),
         (r"min  \(-1\.0 -0\.7 0\.0\);\s*max  \( 8\.0  0\.7 2\.5\);", "min  (-1.5 -2.0 0.0);\n        max  (22.0  2.0 4.5);"),
         (r"levels \(\(1E15 4\)\);", "levels ((1E15 3));"),
         (r"maxLocalCells \d+;", "maxLocalCells 2000000;"),
         (r"maxGlobalCells \d+;", "maxGlobalCells 8000000;"),
         (r"locationInMesh \([^)]*\);", "locationInMesh (-5.0001 5.0001 6.0001);"),
         (r"addLayers\s+true;", "addLayers       false;"))
    edit(s / "forceCoeffs", (r"magUInf\s+20;", f"magUInf         {U};"), (r"lRef\s+1\.42;", "lRef            13.3;"),
         (r"Aref\s+0\.75;", "Aref            1.0;"), (r"CofR\s+\(0\.72 0 0\);", "CofR            (6.6 0 0);"))
    edit(s / "controlDict", (r"endTime\s+500;", "endTime         800;"), (r"writeInterval\s+100;", "writeInterval   800;"),
         (r'\s*#include "streamLines"', ""), (r'\s*#include "wallBoundedStreamLines"', ""),
         (r'\s*#include "ensightWrite"', ""), (r'\s*#include "graphFunctionObject"', ""), (r'\s*#include "foamReport"', ""))
    edit(s / "cuttingPlane", (r"surfaceFormat\s+vtk;", "surfaceFormat   raw;"),
         (r"yNormal\s*\{.*?\}", "yNormal\n        {\n            type        cuttingPlane;\n            point       (0 0.001 0);\n"
                                "            normal      (0 1 0);\n            interpolate true;\n        }\n"
                                "        zNormal\n        {\n            type        cuttingPlane;\n            point       (0 0 1.0);\n"
                                "            normal      (0 0 1);\n            interpolate true;\n        }"))
    (s / "decomposeParDict").write_text(
        "FoamFile { version 2.0; format ascii; class dictionary; object decomposeParDict; }\n"
        f"numberOfSubdomains {CORES};\nmethod scotch;\n")
    edit(case / "Allrun", (r'decompDict="-decomposeParDict system/decomposeParDict\.6"', 'decompDict=""'),
         (r'cp -f \\\s*"\$FOAM_TUTORIALS"/resources/geometry/motorBike\.obj\.gz \\\s*constant/triSurface/', "true"))
    print("case ready:", case.name)
