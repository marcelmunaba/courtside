<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="logo/courtside-logo-dark.svg">
    <img src="logo/courtside-logo.svg" alt="courtside" width="420">
  </picture>
</p>

A Claude skill that analyses tennis videos (serves, forehands, backhands, rallies) and turns them into an honest, phone-friendly recap with measured timing, comparison videos and a short practice plan.

![A serve next to a traced stick figure of Carlos Alcaraz, beside the groundstrokes page of the recap on a phone](images/example-compare.webp)

- `SKILL.md`: the instructions Claude follows.
- `template.html`: the blank recap page. Claude copies it and fills it in, so every recap has the same design.
- `tennis_tools.py`: the helper script (contact sheets, frame strips, motion search, toss fit, landing spots, step-by-step pictures, recap clips, traced ball paths, comparison videos).
- `*.example.json`: example settings for `compare`, `steps`, `recap`, `trace` and `court`.

## Setup

```bash
pip install opencv-python-headless numpy pillow
brew install ffmpeg   # or your system's package manager; only needed to make videos
```

Copy this folder to `~/.claude/skills/courtside` for every project, or to `.claude/skills/courtside` for one project. Start a new session, then type `/courtside` or just share some footage.

Each analysis ends with a phone-friendly recap page, created as a private artifact when your setup supports it, or as a folder otherwise. You don't have to ask for it.

## What to give it

- One or more video files. A serve filmed from behind or from the side works best.
- Which player you are: clothing and side of the court. Only that player is analysed, unless you ask for a comparison with someone else in the footage.
- Which clips to use, and how deep to go: a quick answer or a full recap.

## Example prompts

- "Analyse my technique in these videos. I'm the one in `<clothing>`."
- "What's good about my serve, and what should I fix first?"
- "I keep missing my serve. Is it my toss or my timing?"
- "Compare my forehand and backhand. Which is stronger?"
- "How has my game changed between these clips?"
- "Compare my serve with `<name>`'s, lined up at contact."
- "Make a phone-friendly recap with a practice plan."

## Options

**Footage of a professional player or anyone.** By default, a comparison with another player (`<name>`) uses a traced figure drawn by eye, and the written comparison links the original clip. No footage of them is saved. To get side-by-side frames or a video with the real clip, ask for it:

- "Compare my serve with `<name>`'s, and include the real footage side by side."

Give it your own recording of `<name>`, or a clip it can use. The skill names the source, links the original and reminds you to remove the footage before you share the page or repo publicly. Footage belongs to its owners, so keep it in private copies.

## What you get

A phone-friendly page with three tabs:

- **Home:** a verdict per stroke and what to work on, in order.
- **Serve:** recap video, good serves against net balls, second serve, comparisons, progress and a practice plan.
- **Groundstrokes:** a map of where your balls landed, traced ball paths, clips and a practice plan.

Sections without footage are left out. Times, speeds and distances are estimates, and the page says what the camera couldn't show.

## How long it takes

The scripts read every frame, so the run time grows with the length of the clip and its resolution.

| Clip | Roughly |
|---|---|
| A few seconds | Instant |
| A few minutes of 1080p | A couple of minutes for a contact sheet |
| 15 minutes or more | Several minutes per pass |

To speed it up:

- Look at a slice with `--start` and `--end`.
- Make a smaller copy of very large videos first. `--every` and `--crop` don't make it faster, because every frame is still read.
- Run long passes in the background and carry on.

Comparison videos also take longer with more clips and more time before and after contact.

A full analysis, from the prompt to the finished recap, took about 10 minutes for the 3.6-minute video in the example below.

## Example results

A test run in a fresh chat, with the video already downloaded. This was the whole prompt:

> /courtside Analyse the serve and groundstrokes of the player in white with the white visor in `Anna_Kalinskaya_Wimbledon_Qualifying_2019.webm`

| | |
|---|---|
| Model | Claude Opus 5.5, medium effort |
| Time | About 10 minutes, from the prompt to the finished recap |
| Video | 3 min 37 s fan edit, 854 × 480, mostly crowd and walk-on shots |

What it found:

- **Serve:** 2 serves, one from behind and one from the front. Both show a deep racket drop, both feet off the ground at contact, and a landing on the left foot. It noticed the editor had slowed one clip, so it compared the two as a share of the motion. The other took 0.94 s from toss to contact.
- **Groundstrokes:** 3 forehands from match play, plus a forehand and a two-handed backhand from what looks like the warm-up. 5 more strokes were too far away or unclear to judge. The racket was up and back early on every stroke it judged.
- **What it couldn't see:** where any ball landed, the toss height, how far forward the toss went, and the serve type. It said so on the page instead of guessing.

The recap it built is in [`examples/kalinskaya/`](examples/kalinskaya/), unedited. Open [`index.html`](examples/kalinskaya/index.html) in a browser to see the home, serve and groundstrokes pages with their clips. GitHub shows HTML as code, so download the folder or clone the repo first.

Pictures from that recap. Circles mark what to look at: green is good, orange could be better, red needs fixing, and white just shows where. A few circles sit slightly off the racket; they're left as the run made them.

![Serve from behind: ball leaves the hand, tossing arm straight up, racket deep behind the back, full reach with both feet off the ground](images/example-serve.jpg)

![Forehand from the front: racket up early, racket drops low, contact close to the hip, finish over the left shoulder](images/example-forehand.jpg)

![Backhand from behind: racket set high early, head drops below the ball, chest-high contact with two hands, swing out to the right](images/example-backhand.jpg)

Runs differ. The same prompt and video give a recap with the same structure and similar findings, but the frames picked, the circles, the timings and the wording change from run to run.

The pictures and the example recap are made from [Anna Kalinskaya Wimbledon Qualifying 2019](https://commons.wikimedia.org/wiki/File:Anna_Kalinskaya_Wimbledon_Qualifying_2019.webm) by John Lees Edmondson, licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). They were cropped, slowed and annotated, and are shared under the same licence.
