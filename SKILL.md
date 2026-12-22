---
name: courtside
description: Analyse tennis videos (serves, forehands, backhands, rallies) and turn them into an honest, mobile-friendly recap page with measured timing, side-by-side comparison videos and a short practice plan. Use when someone shares tennis footage and asks what is good, what to fix, how a stroke changed over time, or how it compares with a friend or a pro.
---

# Tennis video analysis

Goal: tell a player what the footage really shows, what to work on first, and make it easy to see for themselves.

Three rules matter more than the rest:

1. **Measure before you explain.** Never name a cause from one clip.
2. **Say what the camera can't show.** "I can't tell from this angle" is a real finding.
3. **Keep it short.** Measure a lot, show little. The player wants the finding, not the working.

## 1. Before you start

Find out or infer:

- Which player it is: clothing, side of the court, right- or left-handed. Check again in every clip.
- When each clip was filmed, and whether a serve is a first or second serve.
- What the player knows that you can't see, such as whether a ball was in. Use their word for it, and note that you did.
- What they want: a quick answer, or a full recap. Match the depth. If they say not to go deep, stop measuring.

Ask at most one or two questions. Start with what you have.

Then list **all** the footage: file, length, size, frame rate, camera position, strokes in it. Track what you have checked. Never imply you reviewed everything if you didn't.

Work on copies. Never change or delete the player's originals.

## 2. Look at the footage

Setup: `pip install opencv-python-headless numpy pillow`, plus `ffmpeg`. The toolkit is `tennis_tools.py` in this skill's folder (section 9).

1. Make a contact sheet of the whole video to find the strokes (`sheet`).
2. Make a frame-by-frame strip around each stroke (`strip`). Crop tightly on the player and enlarge.
3. Open every image and look at it. Write down times from the frame labels.
4. For long videos, use `motion` on a box above the server's head to find likely contacts, then confirm each one by eye.

Notes:

- Use frame timestamps, not frame number divided by fps. Phone and screen recordings often have a variable frame rate.
- Screen recordings of a slowed-down video: divide time by the slow-down factor (quarter speed: factor 4). If a clip was slowed by an unknown amount, compare percentages of the motion, not seconds.
- iPhone HDR video can look washed out after conversion. Darken it slightly if needed.

## 3. Measure

### Serve checkpoints

| Moment | How to spot it |
|---|---|
| Release | First frame with a gap between ball and hand |
| Ball at its top | Highest ball position |
| Racket up | Racket head upright near or above head height |
| Racket drop | Racket tip pointing down behind the back |
| Contact | Ball on the strings, or the frame between "before" and "gone" |
| Landing | First foot down inside the court |

Give times relative to release or contact. Precision is about one frame, so 0.03 s at 30 fps.

Also note: stance (feet stay apart, or back foot steps up), knee bend, jump, reach, lean, which side the racket finishes on, and where the head points at contact.

### Toss

- **Height:** fit a parabola to the ball while it flies freely (`toss`). Gravity gives you the scale in pixels per metre.
- **Left and right:** measurable from the front or behind, as the distance between ball and head at contact.
- **Forward and back:** needs a camera at the side. Don't guess it from the front or behind.

### Rallies

Count each ball: forehand or backhand, one or two hands, deep, short, net or long, contact height, early or late preparation. Keep a "couldn't judge" group. Leave out balls the player fed to themselves, or list them separately.

### Where a ball landed

1. Find the bounce frame: the ball's path turns from down to up. Note the ball's position in the picture.
2. In the same frame, mark at least four court points whose real place is known: line corners, or where the lines meet the net. Five or six are better, because then the error can be checked. Points must be on the ground, so not the top of the net.
3. Run `court`. It turns the bounces into metres, sorts them into short, deep, long and wide, and prints the list for the page's court map.

Positions are metres from the left doubles sideline and metres from the net, on the far half: baseline 11.89, service line 6.40, singles sidelines 1.37 and 9.60, doubles sidelines 0 and 10.97. Deep means past the service line. If the camera moves, mark the points again. Expect 1 to 2 m of error on the far side, and more with a low camera, so treat balls near a line as uncertain.

### Speed

Distance divided by flight time gives the **average speed through the air**. Speed off the racket is higher. Say which one you mean. Don't compare it directly with numbers from an app.

### What each camera can show

| Camera | Good for | Not for |
|---|---|---|
| Side | Toss forward and back, contact point, timing | Left and right |
| Behind or front | Left and right, finish, timing | Forward and back |
| Low, close | Legs, reach | Racket height and timing (looks distorted) |
| Far, wide | Landing spots, tactics, rough timing | Grip, racket angle, spin |

Grip, spin, wrist action and exact racket angle are usually not visible. Say so.

## 4. Decide what it means

- **Compare good balls with misses first.** If a feature looks the same in both, it is not the cause, even if it looks unusual.
- One serve is an example. Give the number of strokes behind every claim.
- Separate three things in your wording: measured, estimated, and guessed.
- Unusual is not wrong. Many styles work. Check whether good players do the same before calling it a fault.
- When you were wrong, correct the page and tell the player in your reply. Don't keep a history of old mistakes on the page.
- Finish with one main priority and at most three more. Each needs a drill and a number to track.
- If the cause can't be seen, the next step is a better test. Example: film 10 tosses from the side and let them drop.

## 5. Comparing with another player

- Search for the style first, then for players who have it. Don't just confirm a name the player suggested. If they suggested one, say so and test it against others.
- List differences as well as similarities.
- Match the camera side. A clip from the other side makes the comparison confusing.
- Line the clips up at **contact**.
- **Default: no real pro footage in the files.** Compare with a traced figure (see below), or describe the pro's motion and link the original clip. **Option: real pro footage.** If the user asks for it ("use the real clip", "include the pro footage"), you may put stills, short excerpts and comparison videos lined up at contact in the files. Take the footage from the user's own recording or a clip they point you to. Name the source and link the original. Tell the user that the page is no longer free of third-party footage, and remind them to remove it before the page or repo is shared publicly.

### Drawing a traced figure

Trace joints by eye every 0.04 s and label the figure as traced. Typical mistakes:

- **Don't mirror it.** A mirrored right-hander becomes a left-hander.
- **Draw the far arm behind the body.** Otherwise the figure looks left-handed at the start of the serve. The arm comes to the front as the body turns.
- **Check the jump.** When a player jumps towards or away from the camera, the feet barely move in the picture. Lift the figure off the ground and shrink its shadow.
- Give it a solid body and a cap brim, so it's clear which way it faces.
- Label every part you estimated.

## 6. Pictures and videos

### Step-by-step pictures

One wide picture per stroke, made with `steps`: four moments side by side, circles on what matters, short labels underneath.

- Serve: toss, tossing arm up, racket ready, contact.
- Groundstrokes: prepare, racket back, contact, finish.
- One or two circles per moment, each with a matching label of two to five words: "Knees bent", "Head drops early".
- Green is good, orange could be better, red needs fixing. White only shows where to look, for things that are neither good nor bad.
- The colours judge technique, not whether the ball went in.
- Title: month or clip, then the result: "December  |  Into the net".
- Check that every circle really sits on the thing it names.

### Recap and stroke clips

Made with `recap`: each stroke at normal speed first, then as a slow close-up after it. Go in order of date and end on the best one. Label each stroke with its month. Use the same style for the good clips, the missed clips, and the forehand and backhand clips.

### Traced ball paths

Made with `trace`: the ball's path is drawn as it flies and the landing spot is circled. Note the ball's position every 2 to 3 frames, from contact to bounce. A few deep and short balls are enough to show the difference. Only trace balls you can really follow.

### Comparison videos

Made with `compare`. A good order:

1. Once through in slow motion (about 4x)
2. Again, pausing about 2 s at each checkpoint, with a short title and one plain sentence
3. Twice at real speed

Rules:

- Make both players about the same size, and keep the feet and the top of the toss in the picture.
- If one clip starts later, dim its panel and write "Footage starts after the toss".
- Captions must match what is on screen at that moment. Check them on still frames before the full render (`--test`).
- Text must be readable on a phone.

## 7. The recap page

One self-contained page plus its media files. Design it for a phone first (390 px wide), and support dark mode.

**Build it every time, without asking.** Every analysis ends with a recap page, even a short one. Don't ask whether to make it. Size it to what was measured: delete the sections there is no footage for, and put the limits on the page. Then create it as a private artifact and give the player the link. Say "created", not "published". Never share it publicly without asking. If no tool for private pages is available, deliver the folder instead.

**Start from `template.html` in this skill's folder.** Copy it, replace every text in [brackets], fill in the data at the bottom, and delete sections there is no footage for, with their menu links. It has the design, the three tabs, the folded pictures, the toss chart and the court map. Keep the design the same from one recap to the next.

**Home**

- One card per stroke: a verdict and one number, good news included
- "What to work on, in this order": 3–4 items, one or two short sentences each

**Serve page**

1. Top: verdict, the counts in one line, one cue, and a chart of toss heights, good serves against net balls
2. Recap video
3. Good or net: the good and missed clips side by side, one small table, one takeaway
4. Second serve: first against second in a table, then what to change
5. Comparison: one section with one block per player, a friend or a pro, all in the same format
6. Progress over the months: one row per topic, with "not known yet" where that's true
7. Practice plan: each session, how to find the cause, what to track
8. Step-by-step pictures, folded

**Groundstrokes page**

1. Top: verdict, the counts in one line, one cue, a map of where the balls landed
2. Results: one table and the traced ball paths
3. Where depth comes from: three short facts
4. Clips, all in one section
5. Over time
6. Practice plan
7. Step-by-step pictures, folded

### Keep it short

Aim for about 1,200 words for the whole page, all views together. For each block, meaning a heading with its video, picture or table:

- The heading states the finding: "Second serve: same motion, but you ease off at the end".
- One video, picture or table carries it.
- Two or three short sentences at most, then one line of small print if it's needed.

What to cut:

- **Repeats.** Each fact appears once. If the table shows it, the text doesn't repeat it. The home page may repeat the main finding.
- **Single measurements.** Group them: "Contact: 0.84–0.86 s on good serves, 0.80–0.93 s on net balls" instead of one row per serve.
- **Method.** How you measured belongs in one line at the end, not in every section.
- **Descriptions of a video** that sits right above the text.
- **File names and timestamps,** unless the player needs them to find a clip.
- **Small sections.** Merge two that make the same point.

What to keep:

- Every video and picture. Fold long picture sets behind "Show all 9 serves" instead of deleting them.
- The uncertainty. Shorter must not mean more certain: "doesn't seem to be the cause" may not become "isn't the cause". Keep the sample size when it's very small, such as "only one serve in June".

### Other rules

- The toss chart needs height measured on several good and missed serves from the same camera. Otherwise leave it out.
- Pick a clear poster image for each video, never a dimmed or blurred frame.
- Tables turn into stacked rows on small screens. Keep them to 3 or 4 columns where you can, with a few words per cell.
- A menu link to a folded section opens it.
- When adding something, fit it into an existing section, and cut what it replaces.
- Open the page at 390 px before you hand it over, and fix what is wrong.

**Wording:** short sentences, everyday words, "you". Lead with the answer. No filler praise: name the thing that is good.

## 8. Check before you deliver

- [ ] Right player, right hand, right date in every clip
- [ ] Every number traces back to a frame or a count
- [ ] Counts add up
- [ ] No claim about something the camera can't show
- [ ] Home, detail pages and videos agree with each other
- [ ] Captions checked on still frames, circles on the right spot
- [ ] No [brackets] and no example data left from the template
- [ ] Read once only to cut: no fact twice, no block over three short sentences of text
- [ ] Nothing became more certain when it got shorter
- [ ] Page opened at 390 px: no sideways scrolling, all media loads, folded sections open
- [ ] Edits really saved: search the file for the new text before publishing

Clean up your own working files at the end, in a separate command from any edit. If a deletion is blocked, leave the files and tell the user.

In the reply, give the main finding, what changed, and what is still uncertain. Keep it to one phone screen.

## 9. Toolkit

The script `tennis_tools.py` sits next to this file. Run it by its full path, wherever this skill is installed, for example `python <skill folder>/tennis_tools.py ...`. It needs opencv, numpy, pillow and ffmpeg (ffmpeg only for videos).

### Commands

```bash
python tennis_tools.py sheet serve.mov --every 2
python tennis_tools.py strip serve.mov --times 73.0,95.8 --crop 1370,290,1530,480
python tennis_tools.py motion serve.mov --box 240,535,560,585
python tennis_tools.py toss --points "0.10,410;0.20,352;0.30,314;0.40,296;0.50,298"
python tennis_tools.py court court.json
python tennis_tools.py steps steps.json --out steps_serve_1.jpg
python tennis_tools.py recap recap.json --out recap.mp4
python tennis_tools.py trace trace.json --out paths.mp4
python tennis_tools.py compare compare.json --test --out check.jpg
python tennis_tools.py compare compare.json --out compare.mp4
```

Each strip row starts at one time from `--times`. Crops are `x0,y0,x1,y1` in source pixels.

### Settings files

There is an example of each in this folder. Copy it and change the values.

- **`compare.example.json`**: `from`, `to`, `starts` and `stops` are real seconds from contact. `contact` is the time in the file. `slow` is how much the recording was slowed down. `starts` is only needed when a clip begins after the toss or freezes at the start.
- **`steps.example.json`**: `t` is the time in the file. Circle positions and sizes (`x`, `y`, `rx`, `ry`) are in source pixels, like `crop`. Use a crop that is about 4 wide by 5 high.
- **`recap.example.json`**: one entry per stroke. `before` and `after` set how many seconds around contact to show at normal speed. `slow` sets the close-up speed.
- **`trace.example.json`**: each point is time in the file, x, y. The last point is the bounce.
- **`court.example.json`**: `points` pairs a spot in the picture with its place on the court in metres. `balls` are the bounces. Add `"doubles": true` to count the doubles alleys as in.
