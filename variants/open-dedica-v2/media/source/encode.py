"""Encode three 4K Blender assembly shots and check the delivered bitstreams.
Python 3.12, imageio-ffmpeg, PyAV, numpy and Pillow. No downloads.
"""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,time
import numpy as np
from PIL import Image
import av,imageio_ffmpeg
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(code,frames,audio,out,limit=300):
 out.mkdir(exist_ok=True,parents=True)
 sequence=[frames/(code+'_%04d.jpg'%n) for n in range(1,limit+1)]
 for p in sequence:
  assert p.is_file(),p.name
  with Image.open(p) as im:assert im.size==(3840,2160)
 assert audio.is_file()
 tag='Open-Dedica-'+code
 dest=out/(tag+'.mp4')
 assert not dest.exists()
 temp=out/(tag+'-encoding.mp4')
 args=[imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-nostdin','-n',
  '-framerate','30','-start_number','1','-threads','2','-i',str(frames/(code+'_%04d.jpg')),
  '-i',str(audio),'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
  '-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p',
  '-c:v','libx264','-profile:v','high','-level:v','5.1','-threads','7','-preset','fast',
  '-crf','16','-maxrate','29M','-bufsize','35M','-g','60','-keyint_min','30',
  '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
  '-c:a','aac','-ar','48000','-ac','2','-b:a','224k','-movflags','+faststart','-t',str(limit/30),
  '-metadata','title=Open Dedica V2 | '+code+' | Assembly',str(temp)]
 print('Encoding',code,limit,flush=True)
 subprocess.run(args,check=True)
 assert 150_000<temp.stat().st_size<49_500_000
 with av.open(str(temp)) as src:
  v=src.streams.video[0];a=src.streams.audio[0]
  assert v.width==3840 and v.height==2160 and v.average_rate==30 and v.frames==limit
  assert a.sample_rate==48000 and a.channels==2
  assert v.codec_context.name=='h264' and a.codec_context.name=='aac'
  assert abs(float(v.duration*v.time_base)-limit/30)<.001
  assert abs(float(a.duration*a.time_base)-limit/30)<.003
  v.codec_context.thread_count=3
  results=[];prev=None
  for idx,f in enumerate(src.decode(video=0),1):
   assert abs(float(f.pts*f.time_base)-(idx-1)/30)<.0001
   # Independent decimated picture check after decoding, all presentation times.
   rgb=f.reformat(width=384,height=216,format='rgb24',src_colorspace='ITU709',interpolation='AREA').to_ndarray()
   assert rgb.std()>10,(idx,rgb.std())
   if idx%5==0 or idx==1:
    with Image.open(sequence[idx-1]) as im:
     im.draft('RGB',(384,216));ref=np.array(im.convert('RGB').resize((384,216),Image.Resampling.LANCZOS))
    diff=np.abs(rgb.astype(np.int16)-ref)
    results.append((idx,round(float(diff.mean()),3),round(float(np.percentile(diff,95)),3)))
    assert diff.mean()<7,(idx,results[-1])
   prev=rgb
  assert idx==limit
 with av.open(str(temp)) as src:
  decoded=np.concatenate([f.to_ndarray() for f in src.decode(audio=0)],axis=1)
  assert decoded.shape[1]>=limit*1600 and decoded.shape[0]==2
  peak=float(np.abs(decoded).max())
  assert .003<peak<1.
  if limit==300:assert np.max(np.abs(decoded[:,415000:]))<.0002
  with av.open(str(audio)) as w:
   raw=np.concatenate([f.to_ndarray().reshape(-1,2) for f in w.decode(audio=0)],axis=0)
  corr=float(np.corrcoef(raw[:limit*1600,0],decoded[0,:limit*1600])[0,1])
  assert corr>.92,corr
 temp.rename(dest)
 if limit==300:
  shutil.copyfile(sequence[0],out/'layers.jpg')
  shutil.copyfile(sequence[-1],out/'poster.jpg')
 result=dict(code=code,pixels=[3840,2160],codec='AVC High / 4:2:0 / Rec.709',frames=limit,fps=30,duration_s=limit/30,audio='AAC 48 kHz stereo',audio_peak=peak,channel_correlation=corr,bytes=dest.stat().st_size,sha256=sha(dest),source_wav_sha256=sha(audio),picture_checks=results,all_frames_decoded=True,pts_exact=True)
 (out/'video.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
 print('Verified',code,limit,dest.stat().st_size,round(corr,4),max(r[1] for r in results),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('code',choices=['B1','A2','A3'])
 p.add_argument('frames',type=Path)
 p.add_argument('audio',type=Path)
 p.add_argument('output',type=Path)
 p.add_argument('--length',type=int,default=300)
 a=p.parse_args();run(a.code,a.frames,a.audio,a.output,a.length)
