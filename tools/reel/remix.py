"""החלפת מוזיקה בסרטון קיים בשיר מהבנק, בלי לרנדר את התמונה מחדש.
python3 remix.py <video.mp4> <song.mp3> <offset_s> <out.mp4> [sfx.wav]
offset: מאיפה בשיר להתחיל (לבחור כך שהפעימה החזקה תיפול על המעבר הראשון).
sfx.wav: אפקטים בלבד (למשל SFX_ONLY=1 python3 sound.py). הכול ~-16 LUFS, דחיסה לפחות מ-10MB."""
import subprocess,sys,json
v,song,off,out=sys.argv[1:5];sfx=sys.argv[5] if len(sys.argv)>5 else None
d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v]))
inp=['-i',v,'-ss',str(off),'-t',str(d),'-i',song]+(['-i',sfx] if sfx else [])
fo=f'afade=t=in:d=0.3,afade=t=out:st={d-1.3}:d=1.3'
fc=f'[1:a]{fo},volume=0.85[m]'+(';[2:a]volume=0.6[s];[m][s]amix=inputs=2:normalize=0[a0]' if sfx else ';[m]anull[a0]')+';[a0]loudnorm=I=-16:TP=-1.5:LRA=11[a]'
br=int((9.3*8e6/d-160e3)/1000)
subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','libx264','-b:v',f'{min(br,6000)}k','-maxrate',f'{min(br,6000)*1.3:.0f}k','-bufsize','8000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-shortest','-movflags','+faststart',out],check=True)
