"""Turn a campsite render into a photo-like picture. The design itself comes from the render.
  python tools/photo.py <picture name in media/> "<place, people, light>" [--seed 3] [--slow] [--polish .3] [--out name]
Qwen-Image-Edit 2511 (Apache 2.0, in ComfyUI on this computer) paints the place, people, dog, fire and plants around the camper.
--polish adds a light pass with Qwen-Image 2512 for real texture. Writes media/photo/<name>-<seed>.png.
Always compare the doors, windows and shape with the render before using a picture. The people and places are computer made. None of them are real."""
import argparse,json,subprocess,sys,time,os,urllib.parse as up,urllib.request as ur
from io import BytesIO
from pathlib import Path
from PIL import Image
ERODE=9; H=Path(__file__).resolve().parents[1]/"media"; API="http://127.0.0.1:8188"; N=lambda c,**i:{"class_type":c,"inputs":i}
KEEP="Turn this 3D render into a real photograph from a high-end camera, natural colors, real textures, soft natural light and real contact shadows. Keep the white travel trailer exactly the same: same shape, position, size, camera angle, doors, windows, dark lower skirt and orange line. Do not add anything to the trailer. This white trailer is the clear star of the picture: sharp, unobstructed, and it appears only once. Any other campers are far behind it, small, softly out of focus, partly hidden by trees, and of an ordinary different design. No text, no logos. "
def paint(src,words,seed,slow,W,HH,mask=None,soft=.35):
    """mask: picture of the camper alone (its alpha). Those pixels keep their shape; soft is how much of the painting may still touch them, for matching light."""
    n=upload(src)
    g={"img":N("LoadImage",image=n),"fit":N("ImageScale",image=["img",0],upscale_method="lanczos",width=W,height=HH,crop="center"),"u":N("UNETLoader",unet_name="qwen_image_edit_2511_fp8mixed.safetensors",weight_dtype="default"),
       "clip":N("CLIPLoader",clip_name="qwen_2.5_vl_7b_fp8_scaled.safetensors",type="qwen_image",device="default"),"vae":N("VAELoader",vae_name="qwen_image_vae.safetensors"),"lat":N("VAEEncode",pixels=["fit",0],vae=["vae",0]),
       "lo":N("LoraLoaderModelOnly",model=["u",0],strength_model=1.0,lora_name="Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors"),"sh":N("ModelSamplingAuraFlow",model=["u" if slow else "lo",0],shift=3.1),"cn":N("CFGNorm",model=["sh",0],strength=1.0)}
    for k,t in (("p",KEEP+words),("n","")): g[k+"00"]=N("TextEncodeQwenImageEditPlus",clip=["clip",0],prompt=t,image1=["fit",0]); g[k+"0"]=N("ReferenceLatent",conditioning=[k+"00",0],latent=["lat",0]); g[k]=N("FluxKontextMultiReferenceLatentMethod",conditioning=[k+"0",0],reference_latents_method="index_timestep_zero")
    g|={"k":N("KSampler",model=["cn",0],positive=["p",0],negative=["n",0],latent_image=["lat",0],seed=seed,steps=22 if slow else 6,cfg=4.0 if slow else 1.0,sampler_name="euler",scheduler="simple",denoise=1.0),"dec":N("VAEDecode",samples=["k",0],vae=["vae",0]),
        "save":N("SaveImage",images=["dec",0],filename_prefix="kammper/photo")}
    if mask:
        from PIL import ImageChops,ImageFilter
        al=Image.open(mask).split()[-1].resize((W,HH),Image.LANCZOS).filter(ImageFilter.MinFilter(ERODE)); m=Image.eval(al,lambda v:round(255*(1-v/255*(1-soft)))).filter(ImageFilter.GaussianBlur(2)); t=H/f"photo/m-{Path(src).stem}.png"; m.convert("RGB").save(t); n2=upload(t)
        g|={"mi":N("LoadImageMask",image=n2,channel="red"),"lm":N("SetLatentNoiseMask",samples=["lat",0],mask=["mi",0]),"dd":N("DifferentialDiffusion",model=["cn",0])}; g["k"]["inputs"]|={"model":["dd",0],"latent_image":["lm",0]}
    return run(g)
def polish(img,words,seed,W,HH,d,steps=24,hold=None):
    """A light second pass with Qwen-Image 2512 for real skin, cloth, grass and film grain."""
    tmp=H/"photo/polish-input.png"; img.save(tmp); n=upload(tmp)
    g={"img":N("LoadImage",image=n),"fit":N("ImageScale",image=["img",0],upscale_method="lanczos",width=W,height=HH,crop="center"),"u":N("UNETLoader",unet_name="qwen_image_2512_fp8_e4m3fn.safetensors",weight_dtype="default"),"clip":N("CLIPLoader",clip_name="qwen_2.5_vl_7b_fp8_scaled.safetensors",type="qwen_image",device="default"),"vae":N("VAELoader",vae_name="qwen_image_vae.safetensors"),
       "lat":N("VAEEncode",pixels=["fit",0],vae=["vae",0]),"sh":N("ModelSamplingAuraFlow",model=["u",0],shift=3.1),"p":N("CLIPTextEncode",clip=["clip",0],text="Candid travel photograph, full-frame camera, 35mm lens, natural light, fine film grain, real skin and fabric texture. A white faceted travel trailer with a dark gray lower skirt and a thin orange line. "+words),"n":N("CLIPTextEncode",clip=["clip",0],text="3D render, CGI, video game, plastic skin, oversaturated, smooth, painting, text, logo"),
       "k":N("KSampler",model=["sh",0],positive=["p",0],negative=["n",0],latent_image=["lat",0],seed=seed,steps=steps,cfg=3.5,sampler_name="euler",scheduler="simple",denoise=d),"dec":N("VAEDecode",samples=["k",0],vae=["vae",0]),"save":N("SaveImage",images=["dec",0],filename_prefix="kammper/polish")}
    if hold is not None:       # gray picture: white stays as painted, gray may change a little, black is free (else this pass draws a second hitch, jack and wires)
        h_=H/"photo/polish-hold.png"; Image.eval(hold.convert("L"),lambda v:255-v).convert("RGB").save(h_); n2=upload(h_)
        g|={"mi":N("LoadImageMask",image=n2,channel="red"),"lm":N("SetLatentNoiseMask",samples=["lat",0],mask=["mi",0]),"dd":N("DifferentialDiffusion",model=["sh",0])}; g["k"]["inputs"]|={"model":["dd",0],"latent_image":["lm",0]}
    return run(g)
def upload(p): return json.loads(subprocess.run(["curl","-sf","-F",f"image=@{p};filename=kam-{os.getpid()}-{Path(p).name}","-F","overwrite=true",API+"/upload/image"],capture_output=True,check=True).stdout)["name"]
def run(g):
    try: j=json.load(ur.urlopen(ur.Request(API+"/prompt",json.dumps({"prompt":g}).encode(),{"Content-Type":"application/json"})))["prompt_id"]
    except ur.HTTPError as e: sys.exit(e.read().decode()[:1500])
    while not (h:=json.load(ur.urlopen(API+"/history/"+j))): time.sleep(1)
    if h[j]["status"]["status_str"]!="success": sys.exit(str(h[j]["status"])[-1500:])
    return Image.open(BytesIO(ur.urlopen(API+"/view?"+up.urlencode(h[j]["outputs"]["save"]["images"][0])).read())).convert("RGB")
def main():
    a=argparse.ArgumentParser(); a.add_argument("name"); a.add_argument("words"); a.add_argument("--seed",type=int,default=1); a.add_argument("--out"); a.add_argument("--slow",action="store_true"); a.add_argument("--polish",type=float,default=0); a=a.parse_args()
    src=H/f"{a.name}.png"; W,HH=Image.open(src).size; (H/"photo").mkdir(exist_ok=True); k=(1664*928/(W*HH))**.5; w,h=round(W*k/16)*16,round(HH*k/16)*16; t=time.time(); o=H/f"photo/{a.out or a.name}-{a.seed}.png"
    E=paint(src,a.words,a.seed,a.slow,w,h); E.save(o); print("painted",o.name,round(time.time()-t),"s",flush=True)
    if a.polish: P=polish(E,a.words,a.seed,w,h,a.polish); P.save(o.with_name(o.stem+"-p.png")); print("polished",round(time.time()-t),"s",flush=True)
if __name__=="__main__": main()
