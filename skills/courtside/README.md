# courtside

A Claude skill that analyses tennis videos (serves, forehands, backhands, rallies) and turns them into an honest, phone-friendly recap with measured timing, comparison videos and a short practice plan. The instructions are in `SKILL.md`; the helper script is `tennis_tools.py`.

## Options

**Real pro footage.** By default, a comparison with a pro uses a traced figure drawn by eye, and the written comparison links the original clip. No pro footage is saved. To get side-by-side frames or a video with the real clip, ask for it:

- "Compare my serve with Alcaraz's, and include the real footage side by side."

Give it your own recording of the pro, or a clip it can use. The skill names the source, links the original and reminds you to remove the footage before you share the page or repo publicly. Match footage belongs to its owners, so keep it in private copies.

## Example prompts

Any of these should start this skill:

- "Do a short analysis of my technique. I'm wearing a blue shirt in the December footage. Leave other months alone."
- "Here's a folder of my serves from June to December. What's good, and what should I fix first?"
- "I keep hitting serves into the net. Is it my toss or my timing?"
- "Why is my backhand shorter than my forehand? Count the rally balls in this video."
- "Has my forehand changed since June?"
- "Compare my serve with Alcaraz's, lined up at contact."
- "Compare my serve with Alcaraz's and include the real footage side by side."
- "Make me a phone-friendly recap page of everything, with a practice plan."

Tell it which player you are (clothing, side of the court) and which clips to use. Only the player you name is analysed. A friend or partner who appears in the footage is left out.

## Example results

These are short excerpts from a real recap, to show the tone and level of detail. The numbers belong to that player, not to you.

**Home page, one line per stroke**

> **Serve: good motion, too many in the net.** 9 of your 27 December serves hit the net. Timing and toss height look the same on good and bad ones.
>
> **Groundstrokes: forehand ahead, backhand finds the net.** 38% of your rally forehands landed deep. 29% of your backhands hit the net.

**What to work on, in this order**

1. **Serve: aim higher over the net.** Swing up at the ball and clear it by about a metre. The net is your most common miss.
2. **Toss: check how far forward it goes.** Film 10 tosses from the side and let them drop. They should land about 30–50 cm inside the baseline.
3. **Backhand: get it over the net.** Legs low, contact in front, and more height.
4. **High balls: move early.** Step in and take it on the rise, or back up and let it drop to waist height.

**Timing, good serves against misses** (seconds after the ball leaves the hand, accurate to about 0.03 s)

| Serve | Ball at its top | Racket up | Contact |
|---|---|---|---|
| Good, clip A at 0:04 | 0.48 s | 0.60 s | 0.84 s |
| Good, clip A at 1:13 | 0.48 s | 0.63 s | 0.86 s |
| Net, clip A at 1:35 | 0.50 s | 0.66 s | 0.93 s |
| Net, clip B at 0:10 | 0.43 s | 0.58 s | 0.80 s |

Good serves and net balls have the same timing. Neither the timing nor the toss height seems to explain the net balls. It could still be a toss too far forward or back, the racket angle, or the swing path. These videos can't show which.

**Step-by-step pictures.** Circles mark what to look at. Green is good, orange could be better, red needs fixing, and white just shows where. Every label has words, not only colour.

A serve that went in:

![Serve that went in: toss, tossing arm up, racket ready, contact](images/serve-in.jpg)

A serve into the net. The toss was the lowest of the six measured, and the rest looks much the same as the good serve:

![Serve into the net: toss, tossing arm up, left arm drops, contact](images/serve-net.jpg)

A one-handed backhand, the best of the set, which landed deep:

![One-handed backhand on a low wide ball: prepare, step in, contact, finish](images/backhand-deep.jpg)

**Comparing with a pro**

*You and Alcaraz: same style, but he lifts the racket sooner.* Your serve and his are lined up at contact. The comparison plays once in slow motion, then with pauses at each checkpoint, then twice at normal speed.

| When | You | Alcaraz |
|---|---|---|
| 0.43 s before contact | Racket at your waist | Racket at head height |
| 0.23 s before contact | Racket up | Slightly ahead, tipping back |
| 0.1 s before contact | Racket points down | Racket points down |

**The same:** the racket hangs low during the toss, the back foot steps up to the front, and you both land on the front foot. He stays in the air slightly longer.

**Worth trying:** start lifting the racket a little sooner and bend your knees more. This could add some easy power. It isn't the reason for your misses.

![You and a traced figure of a pro serve, lined up 0.4 s before contact](images/pro-comparison.jpg)

The figure is traced by eye, so the example shows you and the figure, not match footage. Link the original clips in a real recap: set playback speed to 0.25, and on a computer pause and press `,` and `.` to go one frame at a time.

> The figure is traced by eye. His match clips start after the toss, so the first half of the figure is estimated from another clip, and so is its jump height. One serve each, with slightly different camera angles, so treat this as rough.

**Counts that add up**

| Result | Serves |
|---|---|
| In | 8 |
| Net | 9 |
| Long | 3 |
| Too close to call, or hidden | 7 |

**Groundstrokes**

| Stroke | Past the service line | Short | Net | Long |
|---|---|---|---|---|
| Forehand (32) | 12 (38%) | 13 (41%) | 1 (3%) | 6 (19%) |
| Backhand (24) | 7 (29%) | 10 (42%) | 7 (29%) | 0 |

The forehand misses long, the backhand misses into the net. These are small numbers, so read them as a pattern, not a firm rate.

**Correcting an earlier claim**

> An earlier count included 19 forehands where you dropped the ball and fed it yourself. Those are gentle on purpose, so they made your forehand look shorter than it is.

**Progress, with "not known" where it's true**

| Part | June to December | Detail |
|---|---|---|
| Racket timing | Steady | Up about 0.5 s after the toss in July, 0.7 s in August and 0.6 to 0.7 s in December. |
| Toss placement, forward and back | Not known yet | No month was filmed from the side. The 10-toss check in the plan will show it. |
| Legs, reach, follow-through | Good throughout | You bend, push off the ground and swing all the way through. |

**Limits note**

> Based on your clips from June to 20 December 2026, with every serve checked. Timing was measured on six and the toss on 20. Wrist action, spin and exact racket angle can't be seen in these videos.
