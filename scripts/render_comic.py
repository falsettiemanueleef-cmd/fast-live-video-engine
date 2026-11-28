import argparse, json, math, subprocess, tempfile, wave, struct
from pathlib import Path
from fractions import Fraction
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=720,1280,30
INK='#20243b'; CREAM='#fff8e9'; BLUE='#c5e9f4'; GOLD='#ffd268'
def font(n): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
def wrap(d,s,f,w):
    lines=[]; line=''
    for word in s.split():
        candidate=(line+' '+word).strip()
        if line and d.textlength(candidate,font=f)>w: lines.append(line); line=word
        else: line=candidate
    return '\n'.join(lines+[line])
def panel(scene,i,n,title,path):
    im=Image.new('RGB',(W,H),CREAM); d=ImageDraw.Draw(im)
    d.rounded_rectangle((30,55,690,1180),36,fill=BLUE,outline=INK,width=6)
    d.text((55,85),'FAST LIVE  /  COMICS',font=font(23),fill=INK)
    d.text((55,132),wrap(d,title,font(38),610),font=font(38),fill=INK,spacing=6)
    d.rounded_rectangle((62,245,658,455),35,fill='white',outline=INK,width=5)
    d.polygon([(200,451),(280,451),(220,508)],fill='white',outline=INK,width=4)
    msg=wrap(d,scene['text'],font(36),535); d.multiline_text((360,350),msg,font=font(36),fill=INK,anchor='mm',align='center',spacing=9)
    # Original cartoon character and refrigerator; expressions vary per scene.
    d.rectangle((35,970,685,1135),fill='#e8bd92'); d.line((35,970,685,970),fill=INK,width=5)
    d.rounded_rectangle((413,515,635,965),24,fill='#f9ffff',outline=INK,width=7)
    d.line((416,665,632,665),fill=INK,width=6); d.rounded_rectangle((438,560,452,634),5,fill=INK); d.rounded_rectangle((438,709,452,800),5,fill=INK)
    if scene.get('open'):
        d.rounded_rectangle((427,680,621,950),12,fill='#607b92',outline=INK,width=5)
        for yy in (760,850): d.line((438,yy,610,yy),fill='#bcd7e4',width=5)
        d.polygon([(622,680),(674,710),(674,943),(622,950)],fill='#edfaff',outline=INK,width=5)
    d.ellipse((87,951,341,990),fill='#bb956d')
    d.line((185,843,157,950,112,950),fill=INK,width=21); d.line((252,843,282,950,326,950),fill=INK,width=21)
    d.rounded_rectangle((129,697,297,863),35,fill='#f77762',outline=INK,width=6)
    d.line((140,737,95,797),fill=INK,width=13); d.line((286,737,365,717),fill=INK,width=13)
    d.ellipse((124,533,302,714),fill=GOLD,outline=INK,width=7)
    d.arc((135,530,288,615),185,355,fill=INK,width=15)
    for x in (179,246): d.ellipse((x,605,x+15,625),fill=INK)
    mood=scene.get('mood','hope')
    if mood=='sad': d.arc((189,656,242,692),190,350,fill=INK,width=6)
    elif mood=='shock': d.ellipse((202,648,230,680),fill=INK)
    else: d.arc((190,637,245,675),0,180,fill=INK,width=6)
    d.text((360,1080),wrap(d,scene.get('caption',''),font(30),570),font=font(30),fill=INK,anchor='mm',align='center')
    d.text((360,1215),f'{i+1} / {n}',font=font(22),fill=INK,anchor='mm'); im.save(path)
def music(path,duration):
    rate=44100; notes=[60,64,67,69,67,64,62,65,69,67,64,60,55,59,62,60]
    with wave.open(str(path),'wb') as w:
        w.setparams((1,2,rate,0,'NONE','not compressed')); data=bytearray()
        for i in range(round(rate*duration)):
            t=i/rate; beat=int(t/0.28); q=t%0.28; f=440*2**((notes[beat%len(notes)]-69)/12)
            env=min(q/.018,1)*math.exp(-q*13); bass=math.sin(2*math.pi*(f/2)*q)*math.exp(-q*18)
            v=(.20*math.sin(2*math.pi*f*q)+.045*math.sin(4*math.pi*f*q))*env+.045*bass
            fade=min(1,t/.12,max(0,(duration-t)/.18)); data.extend(struct.pack('<h',int(32767*v*fade)))
        w.writeframes(data)
def run(args): subprocess.run(args,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def render(brief,out):
    scenes=brief['scenes']; seconds=int(brief.get('scene_seconds',5)); duration=len(scenes)*seconds
    if not 15<=duration<=30: raise ValueError('Duration must be 15–30 seconds')
    with tempfile.TemporaryDirectory() as td:
        p=Path(td); clips=[]
        for i,scene in enumerate(scenes):
            img=p/f'{i}.png'; clip=p/f'{i}.mp4'; panel(scene,i,len(scenes),brief['title'],img)
            run(['ffmpeg','-y','-i',str(img),'-vf',f"zoompan=z='1+0.035*on/{seconds*FPS}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={seconds*FPS}:s=1080x1920:fps=30,format=yuv420p",'-frames:v',str(seconds*FPS),'-r','30','-fps_mode','cfr','-c:v','libx264','-preset','veryfast','-crf','22',str(clip)]); clips.append(clip)
        concat=p/'concat.txt'; concat.write_text(''.join(f"file '{c.name}'\n" for c in clips)); audio=p/'music.wav'; music(audio,duration)
        run(['ffmpeg','-y','-f','concat','-safe','0','-i',str(concat),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart','-t',str(duration),str(out)])
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out)])); v=next(s for s in data['streams'] if s['codec_type']=='video'); a=next(s for s in data['streams'] if s['codec_type']=='audio')
    if not (all(Fraction(v[k])==FPS for k in ('r_frame_rate','avg_frame_rate')) and (v['width'],v['height'],v['codec_name'],v['pix_fmt'],a['codec_name'])==(1080,1920,'h264','yuv420p','aac')):
        raise RuntimeError('Invalid social export')
    print('Validated 30 FPS / 1080x1920 / H264 / AAC')
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('brief'); ap.add_argument('--output',default='fast-live-comic.mp4'); args=ap.parse_args(); render(json.loads(Path(args.brief).read_text()),Path(args.output).resolve())
