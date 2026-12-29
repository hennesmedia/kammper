"""Where the drag comes from, front to back: python tools/wind/bins.py case [case...]   (run.py must sit beside it)"""
import sys,run,re
from pathlib import Path
D='''binF
{ type binField; libs (fieldFunctionObjects); binModel singleDirectionUniformBin; fields (forceCoeff); patches (motorBikeGroup); decomposePatchValues true; CofR (6.6 0 0); porosity false; p p; U U; rho rhoInf; rhoInf 1; magUInf 29.06; lRef 13.3; Aref 1; liftDir (0 0 1); dragDir (1 0 0); pitchAxis (0 1 0); binData { nBin 60; direction (1 0 0); cumulative no; } writeControl timeStep; writeInterval 1; }
'''
for n in sys.argv[1:]:
    c=run.W/n; (c/"system/fcW").write_text("FoamFile { version 2.0; format ascii; class dictionary; object fcW; }\ntype forceCoeffs; libs (forces); patches (motorBikeGroup); rho rhoInf; rhoInf 1; magUInf 29.06; lRef 13.3; Aref 1; liftDir (0 0 1); dragDir (1 0 0); pitchAxis (0 1 0); CofR (6.6 0 0); writeFields yes; useNamePrefix false; writeControl timeStep; writeInterval 1;\n"); (c/"system/binF").write_text("FoamFile { version 2.0; format ascii; class dictionary; object binF; }\n"+D.split("{",1)[1].rsplit("}",1)[0])
    keep=(c/"log.simpleFoam").read_bytes()
    try: run.go(c,"simpleFoam","-postProcess","-funcs","(fcW binF)","-latestTime",par=True)
    finally: (c/"log.bins").write_bytes((c/"log.simpleFoam").read_bytes()); (c/"log.simpleFoam").write_bytes(keep)
