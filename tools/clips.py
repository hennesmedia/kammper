"""Turns finished photos into short looping clips. People, dog, fire, water and leaves move. The camper is put back from the photo in every frame, so its shape can't drift.
  python tools/clips.py [names]     media/final/<name>.png + media/base/<name>-mask.png -> media/clips/<name>.mp4
Wan 2.2 image to video (Apache 2.0) in ComfyUI. The first and last frame are the same photo, so it loops."""
import subprocess, sys, time, json, urllib.parse as up, urllib.request as ur
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).parent)); import photo as P
N = P.N; O = P.H/"clips"
STILL = "Locked tripod shot, the camera does not move at all. The trailer stands perfectly still. "
C = {  # name: (what moves, seed)
"home-wide": ("The campfire flickers with small sparks, the parents and kids talk, laugh and gently move, the golden Labrador breathes, wags its tail and turns its head, grass sways in a light breeze, the evening light holds.", 1),
"R-top-wide": ("The father pours steaming coffee, the girl gently plays with the golden dog, the dog wags its tail, mist drifts over the river, water flows, a few autumn leaves fall.", 1),
"L-top-wide": ("The sea oats sway in the wind, the children walk slowly, clouds drift, small waves roll in the distance.", 1),
"U-top-wide": ("The mother and son walk slowly, the dog trots, the grass moves in a light breeze, the lake ripples, clouds drift.", 1),
"S-top-wide": ("The two friends point at the map and talk, the dog sniffs around, sagebrush moves in the wind.", 1),
"U-boulders": ("The campfire flickers, the two people talk quietly and warm their hands, stars twinkle.", 1),
"R-mesa": ("Father and son look up and point at the sky, the dog turns its head, stars twinkle.", 1),
"L-liveoak": ("The Spanish moss sways, the campfire flickers, the family eats and talks, lanterns glow.", 1)}
NEG = "camera movement, zoom, pan, morphing, extra limbs, deformed hands, text, watermark, flicker, blurry"
def wan(img, words, seed, W=1280, H=720, F=81):
    t = Path(P.H/"photo/clip-in.png"); img.save(t); n = P.upload(t); g = {"img": N("LoadImage", image=n), "clip": N("CLIPLoader", clip_name="umt5_xxl_fp8_e4m3fn_scaled.safetensors", type="wan", device="default"), "vae": N("VAELoader", vae_name="wan_2.1_vae.safetensors"),
        "p": N("CLIPTextEncode", clip=["clip", 0], text=STILL+words), "n": N("CLIPTextEncode", clip=["clip", 0], text=NEG), "c": N("WanFirstLastFrameToVideo", positive=["p", 0], negative=["n", 0], vae=["vae", 0], width=W, height=H, length=F, batch_size=1, start_image=["img", 0], end_image=["img", 0])}
    for k in ("high", "low"): g |= {k+"u": N("UNETLoader", unet_name=f"wan2.2_i2v_{k}_noise_14B_fp8_scaled.safetensors", weight_dtype="default"), k+"l": N("LoraLoaderModelOnly", model=[k+"u", 0], strength_model=1.0, lora_name=f"wan2.2_i2v_lightx2v_4steps_lora_v1_{k}_noise.safetensors"), k+"s": N("ModelSamplingSD3", model=[k+"l", 0], shift=5.0)}
    ks = dict(positive=["c", 0], negative=["c", 1], noise_seed=seed, steps=6, cfg=1.0, sampler_name="euler", scheduler="simple")
    g |= {"a": N("KSamplerAdvanced", model=["highs", 0], add_noise="enable", latent_image=["c", 2], start_at_step=0, end_at_step=3, return_with_leftover_noise="enable", **ks), "b": N("KSamplerAdvanced", model=["lows", 0], add_noise="disable", latent_image=["a", 0], start_at_step=3, end_at_step=100, return_with_leftover_noise="disable", **ks),
          "d": N("VAEDecodeTiled", samples=["b", 0], vae=["vae", 0], tile_size=512, overlap=64, temporal_size=64, temporal_overlap=8), "save": N("SaveImage", images=["d", 0], filename_prefix="kammper/clip")}
    j = json.load(ur.urlopen(ur.Request(P.API+"/prompt", json.dumps({"prompt": g}).encode(), {"Content-Type": "application/json"})))["prompt_id"]
    while not (h := json.load(ur.urlopen(P.API+"/history/"+j))): time.sleep(2)
    if h[j]["status"]["status_str"] != "success": sys.exit(str(h[j]["status"])[-1500:])
    return [Image.open(BytesIO(ur.urlopen(P.API+"/view?"+up.urlencode(i)).read())).convert("RGB") for i in h[j]["outputs"]["save"]["images"]]
def make(n):
    words, seed = C[n]; W, H = 1920, 1080; ph = Image.open(P.H/f"final/{n}.png").convert("RGB"); t = time.time()
    k = max(W/ph.width, H/ph.height); full = ph.resize((round(ph.width*k), round(ph.height*k)), Image.LANCZOS); l, u = (full.width-W)//2, (full.height-H)//2; full = full.crop((l, u, l+W, u+H))
    fr = wan(full.resize((1280, 720), Image.LANCZOS), words, seed)[:-1]
    m = Image.open(P.H/f"base/{n}-mask.png").split()[-1]; q = max(W/m.width, H/m.height); m = m.resize((round(m.width*q), round(m.height*q)), Image.LANCZOS); l, u = (m.width-W)//2, (m.height-H)//2; m = m.crop((l, u, l+W, u+H)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.6))
    o = O/f"{n}.mp4"; p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "16", "-i", "-", "-vf", "minterpolate=fps=32:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=none", "-c:v", "libx264", "-crf", "19", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(o)], stdin=subprocess.PIPE)
    for f in fr+fr[:1]: f = f.resize((W, H), Image.LANCZOS); f.paste(full, (0, 0), m); p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); print(time.strftime("%H:%M"), "CLIP", n, round(time.time()-t), "s", flush=True)
if __name__ == "__main__":
    O.mkdir(exist_ok=True)
    for n in sys.argv[1:] or C:
        if not (O/f"{n}.mp4").exists() and (P.H/f"final/{n}.png").exists(): make(n)
    print("CLIPS DONE", flush=True)
