"""和 ComfyUI 溝通：上傳圖、生圖、生影片、下載結果。只用標準函式庫，ComfyUI 在別台電腦也可以（改 config.json 的 host）。"""
import json,os,time,uuid,urllib.request,urllib.parse,urllib.error
CFG=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"config.json"),encoding="utf8")); HOST=CFG["host"].rstrip("/")
MODELS={"diffusion_models":["qwen_image_2.1_int8_convrot.safetensors","minimax_h3_fl2va_pruned_int8_convrot.safetensors"],
 "text_encoders":["qwen3vl_8b_int8_convrot.safetensors","qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors"],
 "vae":["qwen_image_2.1_vae_bf16.safetensors","minimax_h3_video_vae_int8_convrot.safetensors"],
 "loras":["minimax_h3_fl2v_turbo_4step_v1.0_768p_comfyui_bf16.safetensors"]}
def get(p):
    with urllib.request.urlopen(HOST+p,timeout=60) as r: return r.read()
def upload(path):
    b=uuid.uuid4().hex; n=f"xc_{b[:8]}.png"
    d=(f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="{n}"\r\nContent-Type: image/png\r\n\r\n').encode()+open(path,"rb").read()+f"\r\n--{b}--\r\n".encode()
    return json.load(urllib.request.urlopen(urllib.request.Request(HOST+"/upload/image",d,{"Content-Type":f"multipart/form-data; boundary={b}"})))["name"]
def run(g,out):
    q=urllib.request.Request(HOST+"/prompt",json.dumps({"prompt":g}).encode(),{"Content-Type":"application/json"})
    try: pid=json.load(urllib.request.urlopen(q))["prompt_id"]
    except urllib.error.HTTPError as e: raise SystemExit("ComfyUI 不接受這個工作："+e.read().decode("utf8","replace")[:2000])
    while pid not in (h:=json.loads(get("/history/"+pid))): time.sleep(1)
    h=h[pid]
    if h["status"]["status_str"]!="success": raise SystemExit("生成失敗："+json.dumps(h["status"]["messages"][-1],ensure_ascii=False)[:2000])
    f=next(v for o in h["outputs"].values() for l in o.values() if isinstance(l,list) for v in l if isinstance(v,dict) and "filename" in v)
    open(out,"wb").write(get("/view?"+urllib.parse.urlencode({k:f[k] for k in ("filename","subfolder","type")})))
N=lambda c,**i:{"class_type":c,"inputs":i}
def image(prompt,refs,seed,out,edit=False,w=1088,h=1440):
    g={"1":N("UNETLoader",unet_name=MODELS["diffusion_models"][0],weight_dtype="default"),"2":N("QwenImage21Cache",model=["1",0],device="auto",dtype="default"),
     "3":N("CLIPLoader",clip_name=MODELS["text_encoders"][0],type="qwen_image",device="default"),"4":N("VAELoader",vae_name=MODELS["vae"][0]),
     "6":N("TextEncodeQwenImage21",clip=["3",0],vae=["4",0],prompt=prompt,negative_prompt="",resolution=1024),
     "7":N("KSampler",model=["2",0],positive=["6",0],negative=["6",1],seed=seed,steps=25,cfg=1,sampler_name="euler",scheduler="simple",denoise=1),
     "8":N("VAEDecode",samples=["7",0],vae=["4",0]),"9":N("SaveImage",images=["8",0],filename_prefix="xmas_card/still")}
    for i,f in enumerate(refs,1): g[str(10+i)]=N("LoadImage",image=upload(f)); g["6"]["inputs"][f"images.image_{i}"]=[str(10+i),0]
    if edit: g["7"]["inputs"]["latent_image"]=["6",2]
    else: g["5"]=N("EmptyLatentImage",width=w,height=h,batch_size=1); g["7"]["inputs"]["latent_image"]=["5",0]
    run(g,out)
def video(first,last,prompt,seed,frames,out,guides=(),w=1088,h=1440):
    """首格＋尾格＋可選的中間格 [(圖,格號)]；格數必須是 17k+5（22、39、56…）"""
    assert (frames-5)%17==0,"格數必須是 17k+5"
    g={"unet":N("UNETLoader",unet_name=MODELS["diffusion_models"][1],weight_dtype="default"),"clip":N("CLIPLoader",clip_name=MODELS["text_encoders"][1],type="minimax",device="default"),
     "vae":N("VAELoader",vae_name=MODELS["vae"][1]),"lora":N("LoraLoaderModelOnly",model=["unet",0],strength_model=1,lora_name=MODELS["loras"][0])}
    def pic(k,p):
        g["l"+k]=N("LoadImage",image=upload(p))
        g[k]=N("ResizeImageMaskNode",**{"resize_type":"scale dimensions","resize_type.width":w,"resize_type.height":h,"resize_type.crop":"center","scale_method":"lanczos","input":["l"+k,0]}); return [k,0]
    g["i2v"]=N("MiniMaxH3ImageToVideo",clip=["clip",0],vae=["vae",0],prompt=prompt,width=w,height=h,length=frames,first_frame=pic("first",first),last_frame=pic("last",last)); c=["i2v",0]; l=["i2v",1]
    for i,(p,n) in enumerate(guides): g[f"g{i}"]=N("MiniMaxH3AddGuide",positive=c,latent=l,frame_idx=n,vae=["vae",0],image=pic(f"mid{i}",p)); c=[f"g{i}",0]
    g.update(noise=N("RandomNoise",noise_seed=seed),smp=N("KSamplerSelect",sampler_name="res_multistep"),sch=N("BasicScheduler",model=["lora",0],scheduler="simple",steps=4,denoise=1),
     guider=N("BasicGuider",model=["lora",0],conditioning=c),run=N("SamplerCustomAdvanced",noise=["noise",0],guider=["guider",0],sampler=["smp",0],sigmas=["sch",0],latent_image=l),
     dec=N("VAEDecode",samples=["run",0],vae=["vae",0]),vid=N("CreateVideo",fps=24,images=["dec",0]),save=N("SaveVideo",filename_prefix="xmas_card/clip",format="auto",codec="auto",video=["vid",0]))
    run(g,out)
