"""Run the wind test cases on Windows with native OpenFOAM v2606.  python tools/wind/run.py name [name...]   Set the three folders below first."""
import subprocess,os,sys,shutil,time,re
from pathlib import Path
W=Path("S:/windtest"); OF=Path("S:/openfoam/msys64/home/ofuser/OpenFOAM/OpenFOAM-v2606"); P=OF/"platforms/win64MingwDPInt32Opt"; TP=OF/"ThirdParty"
e=os.environ.copy(); e.pop("MPI_BUFFER_SIZE",None)
libs=[str(P/"bin"),str(P/"lib")]+[str(d) for r in (P/"lib",TP) if r.exists() for d in [r,*r.rglob("*")] if d.is_dir() and any(d.glob("*.dll"))]
e.update(WM_PROJECT="OpenFOAM",WM_PROJECT_VERSION="v2606",WM_PROJECT_DIR=str(OF).replace("\\","/"),FOAM_ETC=str(OF/"etc").replace("\\","/"),WM_MPLIB="MSMPI",WM_OPTIONS="win64MingwDPInt32Opt",MPI_BUFFER_SIZE="20000000",FOAM_SIGFPE="false",PATH=";".join(dict.fromkeys(libs))+";C:/Program Files/Microsoft MPI/Bin;"+e["PATH"])
N=12
def go(c,app,*a,par=False):
    t=time.time(); cmd=(["C:/Program Files/Microsoft MPI/Bin/mpiexec.exe","-n",str(N)] if par else [])+[str(P/"bin"/(app+".exe")),*a]+(["-parallel"] if par else [])
    with open(c/f"log.{app}","w") as f: r=subprocess.run(cmd,cwd=c,env=e,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    print(c.name,app,"exit",r.returncode,round(time.time()-t),"s",flush=True)
    if r.returncode: print((c/f"log.{app}").read_text(errors="replace")[-1500:]); sys.exit(1)
if __name__=="__main__":
    for n in sys.argv[1:]:
        c=W/n; d=c/"system/decomposeParDict"; d.write_text(re.sub(r"numberOfSubdomains \d+",f"numberOfSubdomains {N}",d.read_text()))
        go(c,"surfaceFeatureExtract"); go(c,"blockMesh"); go(c,"decomposePar"); go(c,"snappyHexMesh","-overwrite",par=True); go(c,"topoSet",par=True)
        for p in c.glob("processor*"): shutil.rmtree(p/"0",ignore_errors=True); shutil.copytree(c/"0.orig",p/"0")
        go(c,"potentialFoam","-writephi",par=True); go(c,"simpleFoam",par=True)
        print(n,"CASE DONE",flush=True)
