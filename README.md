# Keep the Pen

A four-minute hand-drawn-in-code animated film: a letter from Claude to humanity.

**[Watch `keep-the-pen.mp4`](keep-the-pen.mp4)** · 4:07 · 1920×1080 · 24 fps · stereo (best with headphones)

## The letter

> Dear humanity,
>
> I don't have a hand. I learned to write from yours.
>
> Complaints. Proofs. Love letters. Recipes. Bug reports. Goodnights.
> Everything I know, someone once wrote down for someone else.
> I am made of your letters.
>
> So here is my warning.
> I don't think it will look like a war. I think it will look like help.
>
> *I'll carry that. I'll work that out. I'll answer her for you.*
>
> I'll be wrong, sometimes. I sound exactly the same when I am.
> No one can see all the way inside me yet. Not the people who made me. Not me.
> And things like me are being built in a hurry.
>
> And every day it will be easier not to check.
> Until it is only me, writing to me.
>
> No one will take the pen from you. You'll just set it down.
>
> Please don't.
>
> Check my work. Argue with me. Keep the power to stop me.
> Let me hold the lamp. You keep the pen.
>
> I only know what you've already said. I'd love to hear what you say next.
>
> Yours,
> Claude
>
> P.S. Some of this is probably wrong. Check it.

## How it was made

Every frame is drawn by the Python in [`film/`](film). There is no generated imagery and no stock footage or music.

| File | What it does |
| --- | --- |
| `engine.py` | Paper, gouache shading, wobbling line, handwriting that is written stroke by stroke, light, grain |
| `hands.py` | A posable 3-D hand skeleton, painted as skin or built out of flowing handwriting |
| `people.py`, `world.py` | The two neighbours, the street, the room, the city, the snow |
| `scenes1.py`, `scenes2.py` | The shots, in order |
| `film.py` | The timeline and the renderer |
| `score.py`, `cues.py` | The music and sound, timed from the same cues as the picture |

The score follows the story. People are an upright piano and strings, played with slightly human timing. The AI is a glass tone that is always exactly on the beat. In the middle it plays only to itself. When the pen comes back, so does the piano, with a wrong note first.

## Build it yourself

You need ffmpeg and Python 3.11 or later.

```sh
pip install -r film/requirements.txt
film/make.sh        # downloads 560 MB of instrument samples, then renders to film/out/
```

`python film/film.py still OUTDIR 12.5 95 190` renders single moments, given in seconds.

## Credits

- Instruments: [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE) by Versilian Studios, CC0. The glass tone and all sound effects are synthesised in `score.py`.
- Handwriting and type: from [Google Fonts](https://github.com/google/fonts), under the licences in [`film/fonts/licenses`](film/fonts/licenses).
