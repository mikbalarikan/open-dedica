"""Original synthetic fitting sounds. No captured or third party audio."""
from pathlib import Path
import numpy as np
import wave,subprocess,shutil,imageio_ffmpeg
from scipy.signal import butter,sosfilt
out=Path(__file__).resolve().parent
tmp=out/'.scratch'
tmp.mkdir(exist_ok=True)
sr=48000
audio=np.zeros((16*sr,2))
rng=np.random.default_rng(41)
def noise(t,lo,hi):
    y=sosfilt(butter(3,[lo,hi],btype='bandpass',fs=sr,output='sos'),rng.normal(size=len(t)))
    return y/np.std(y)
def lay(start,sig,pan):
    i=round(start*sr)
    a=audio[i:i+len(sig)]
    a+=sig[:len(a),None]*np.sqrt([(1-pan)*.5,(1+pan)*.5])
def knock(at,tone,gain,pan,ring=0.):
    t=np.arange(round(sr*.53))/sr
    s=noise(t,110,830)*.32*np.exp(-t*54)
    s+=noise(t,1150,6100)*.19*np.exp(-t*267)
    for i,(freq,mag,rate) in enumerate([(tone*.56,.5,25),(tone,.64,39),(tone*1.48,.28,52),(tone*3.1,.19,96),(tone*5.3,.105,120)]):
        s+=mag*np.sin(2*np.pi*freq*t)*np.exp(-t*rate)
    if ring:
        for f in (1238,2004,3234):
            s+=ring*.18*np.sin(t*2*np.pi*f)*np.exp(-t*10)
    lay(at,s*gain*(1-np.exp(-t*2700)),pan)
def move(a,b,pan,gain,drag=False):
    t=np.arange(round((b-a)*sr))/sr
    u=t/(b-a)
    env=np.sin(np.pi*u)**2.4
    s=noise(t,90,470)*.65+noise(t,470,1460)*.19
    if drag:
        s+=noise(t,1300,3800)*.10
        s*=.84+.075*np.sin(2*np.pi*26*t)+.18*noise(t,4,25)
    lay(a,env*gain*s,pan)
for a,b,p,k in [(1.2,2.78,0,.052),(2.92,4.02,.1,.027),(4.25,5.9,-.35,.035),(5.64,7.1,.34,.039),(6.17,7.66,-.53,.05),(7.8,9.18,0,.05),(8.52,10.29,-.55,.063),(9.73,11.34,.23,.095),(11.52,12.8,.34,.08),(12.4,13.32,.23,.056),(14.,14.78,.11,.084)]:move(a,b,p,k,a>=9.7)
for a,tone,amp,p,ring in [(2.68,195,.50,0,0),(2.745,277,.27,.17,0),(2.88,497,.12,-.16,.7),(3.19,287,.24,.05,0),(3.53,229,.27,-.13,0),(3.89,183,.31,0,0),(4.31,293,.19,-.31,.35),(4.50,435,.19,.16,.54),(5.03,383,.33,.1,.82),(5.76,214,.4,-.38,.08),(6.8,314,.22,.21,0),(7.,189,.27,.28,0),(7.58,212,.41,-.32,0),(8.25,340,.26,-.54,0),(8.6,273,.22,-.6,0),(9.06,230,.41,.02,0),(9.14,430,.17,.15,.4),(10.19,184,.49,-.31,0),(11.13,431,.26,.23,.52),(11.24,199,.41,.12,0),(12.76,226,.40,.20,0),(12.803,358,.16,.1,.58),(13.85,328,.44,.07,1),(14.738,210,.54,.07,.64),(14.802,444,.38,.05,1.3)]:knock(a,tone,amp,p,ring)
dry=audio.copy()
for i,delay in enumerate([.019,.027,.034,.051,.066,.092,.127,.163,.22,.281]):
    j=round(delay*sr)
    audio[j:]+=dry[:-j,::-1 if i%2 else 1]*(.11*np.exp(-8*delay))
audio=np.tanh(audio*1.6)
audio*=.69/np.max(np.abs(audio))
with wave.open(str(tmp/'sound.wav'),'wb') as w:
    w.setparams((2,2,sr,0,'NONE','NONE'))
    w.writeframes((audio*32767).astype('<i2').tobytes())
ff=imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([ff,'-hide_banner','-loglevel','error','-y','-i',str(tmp/'film.mp4'),'-i',str(tmp/'sound.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out/'KARDAG-D12-Assembly.mp4')],check=True)
shutil.copyfile(tmp/'film.mp4',out/'KARDAG-D12-Assembly-Silent.mp4')
