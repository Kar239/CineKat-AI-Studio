from flask import Flask, request, render_template_string, send_file
from pathlib import Path
import tempfile, subprocess, shutil
app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=150*1024*1024
PAGE='''<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><title>CineKat Studio</title><style>body{background:#111827;color:#eee;font:16px system-ui;max-width:680px;margin:auto;padding:24px}section{background:#1f2937;padding:20px;border-radius:16px}input,select,button{display:block;margin:12px 0;max-width:100%;padding:10px}button{background:#fbbf24;border:0;border-radius:8px;font-weight:bold}</style><h1>CineKat AI Studio</h1><p>Local editing prototype</p><section><form method=post action=/render enctype=multipart/form-data><label>Video clips (in selection order)</label><input type=file name=clips accept="video/*" multiple required><label>Optional narration</label><input type=file name=voice accept="audio/*"><label>Output format</label><select name=mode><option value=wide>Landscape 720p</option><option value=short>Vertical short (first 60 seconds)</option></select><button>Render MP4</button></form></section><p>Style analysis, Telugu voice, subtitles, thumbnails and SEO: planned, not implemented.</p>'''
@app.get('/')
def home(): return render_template_string(PAGE)
def run(*args): subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y',*map(str,args)],check=True,timeout=600)
@app.post('/render')
def render():
    clips=[f for f in request.files.getlist('clips') if f.filename]
    if not clips or len(clips)>12: return 'Select 1–12 clips',400
    short=request.form.get('mode')=='short'; w,h=(720,1280) if short else (1280,720)
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        try:
            for i,f in enumerate(clips):
                src=p/f'in{i}'; f.save(src)
                run('-i',src,'-t','120','-map','0:v:0','-an','-vf',f'scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30','-c:v','libx264','-pix_fmt','yuv420p',p/f'clip{i}.mp4')
            (p/'list.txt').write_text('\n'.join(f"file 'clip{i}.mp4'" for i in range(len(clips))))
            run('-f','concat','-safe','1','-i',p/'list.txt','-c','copy',p/'joined.mp4')
            args=['-i',p/'joined.mp4']; voice=request.files.get('voice')
            if voice and voice.filename:
                voice.save(p/'voice'); args+=['-i',p/'voice','-map','0:v:0','-map','1:a:0','-c:a','aac','-af','apad','-shortest']
            args+=['-c:v','copy']; args+=['-t','60'] if short else []
            run(*args,'-movflags','+faststart',p/'output.mp4')
            import io
            return send_file(io.BytesIO((p/'output.mp4').read_bytes()),mimetype='video/mp4',as_attachment=True,download_name='cinekat.mp4')
        except (subprocess.SubprocessError,OSError): return 'Rendering failed. Check file formats and FFmpeg installation.',400
if __name__=='__main__': app.run(host='127.0.0.1',port=8000)
