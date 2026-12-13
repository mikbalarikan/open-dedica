"""Encode the Sedef 02 Blender frames and original Foley master."""
from pathlib import Path
import argparse
import subprocess
import imageio_ffmpeg

def run(*args):
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('output',type=Path)
    directory=ap.parse_args().output.resolve()
    sequence=directory/'frames'/'%04d.png'
    assert all((directory/'frames'/f'{i:04d}.png').is_file() for i in range(1,133))
    sound=directory/'foley.wav'
    if not sound.is_file():
        raise ValueError('Run python foley.py <output>/foley.wav first')
    # Hold the lit hero pose for the final half-second while the sound resolves.
    finish='trim=end_frame=132,tpad=stop_mode=clone:stop=12'
    run('-framerate',24,'-start_number',1,'-i',sequence,'-i',sound,'-map','0:v','-map','1:a',
        '-c:v','libx264','-profile:v','high','-crf',15,'-preset','slow','-pix_fmt','yuv420p',
        '-vf',finish+',scale=out_color_matrix=bt709','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
        '-c:a','aac','-b:a','256k','-movflags','+faststart','-t','6',
        '-metadata','title=Sedef 02 | Open Dedica',directory/'Sedef-02.mp4')
    run('-framerate',24,'-start_number',1,'-i',sequence,'-filter_complex',
        '[0:v]'+finish+',fps=12,scale=640:-1:flags=lanczos,split[s][c];[s]palettegen=stats_mode=diff[p];[c][p]paletteuse=dither=bayer:bayer_scale=3',
        '-loop',0,directory/'assembly.gif')

if __name__=='__main__':
    main()
