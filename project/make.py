"""聖誕賀卡一條龍。先看 SKILL.md。
python make.py check              檢查 ComfyUI、模型、ffmpeg、字型
python make.py motion [名稱…]     關鍵圖挑好後生動態：eye bust throw card bloom spin（不給名稱＝全部，已存在的跳過）
python make.py film 輸出.mp4      剪接＋配樂（沒設定音樂就輸出無聲版）"""
import json,os,shutil,subprocess as sp,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cardlib
T=os.path.dirname(os.path.abspath(__file__)); PY=[sys.executable,"-X","utf8"]
def check():
    ok=True
    def say(b,t):
        nonlocal ok; ok&=bool(b); print("OK  " if b else "缺少",t)
    for x in ("ffmpeg","ffprobe"): say(shutil.which(x),x)
    try: import title; say(True,"字型 "+title.font())
    except SystemExit as e: say(False,str(e))
    try: info=json.loads(cardlib.get("/object_info"))
    except Exception as e: say(False,f"ComfyUI {cardlib.HOST}（{e}）"); return ok
    say(True,"ComfyUI "+cardlib.HOST)
    for x in ("main","eye","fabric"): say(os.path.exists(f"{T}/ref/{x}.png"),f"參考圖 ref/{x}.png"+("" if os.path.exists(f"{T}/ref/{x}.png") else "：請自備，見 ref/README.md"))
    for n in ("QwenImage21Cache","TextEncodeQwenImage21","MiniMaxH3ImageToVideo","MiniMaxH3AddGuide","ResizeImageMaskNode"): say(n in info,"節點 "+n+("" if n in info else "：請更新 ComfyUI"))
    for d,ms in cardlib.MODELS.items():
        have=json.loads(cardlib.get("/models/"+d))
        for m in ms: say(any(os.path.basename(x.replace("\\","/"))==m for x in have),f"模型 {d}/{m}")
    return ok
def motion(names):
    from still import pk
    P=json.load(open(T+"/motion.json",encoding="utf8")); os.makedirs(T+"/clips",exist_ok=True); dark=T+"/stills/line_dark.png"
    J={"eye":(pk("eye"),pk("eye_shut"),22,[]),"bust":(pk("bust"),pk("bust"),22,[]),"throw":(pk("bust"),pk("throw"),22,[]),"card":(pk("card"),pk("card_wink"),22,[]),
       "bloom":(dark,pk("bloom"),56,[]),"spin":(T+"/ref/main.png",pk("spin_cover"),56,[(pk("spin_mid"),22)])}
    for k in names or J:
        o=f"{T}/clips/{k}.mp4"
        if os.path.exists(o): print("已存在，跳過",k); continue
        if k=="bloom": sp.check_call(PY+[T+"/line_dark.py",pk("line"),dark])
        a,b,n,g=J[k]; t=time.time(); cardlib.video(a,b,P[k],3,n,o,g); print("OK",k,f"{time.time()-t:.0f} 秒",flush=True)
def film(out):
    d=T+"/build"; os.makedirs(d,exist_ok=True); R=[(0,36),(36,60),(60,96),(96,144),(144,192)]
    ps=[sp.Popen(PY+[T+"/film.py",f"{d}/s{i}.mp4",str(a),str(b)]) for i,(a,b) in enumerate(R)]
    if any([p.wait() for p in ps]): sys.exit("剪接失敗，看上面的錯誤")
    open(d+"/list.txt","w").write("".join(f"file 's{i}.mp4'\n" for i in range(5))); v=d+"/silent.mp4"
    sp.check_call(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",d+"/list.txt","-c","copy",v])
    if cardlib.CFG["music"]: sp.check_call(PY+[T+"/music.py",v,out])
    else: shutil.copy(v,out); print("config.json 沒設定音樂，輸出無聲版")
    print("完成",out)
if __name__=="__main__":
    a=sys.argv[1:]
    if a[:1]==["check"]: sys.exit(0 if check() else 1)
    elif a[:1]==["motion"]: motion(a[1:])
    elif a[:1]==["film"] and len(a)==2: film(a[1])
    else: sys.exit(__doc__)
