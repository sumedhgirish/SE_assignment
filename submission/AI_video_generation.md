# AI usage: generating the gameplay videos

This is the part of the LLM chat about making the before/after videos. It is
an excerpt, not the full chat history.

**LLM used:** Claude Code (Claude Opus 5.5)

## Prompts

> Can you help create(record) the two videos they asked

> Do NOT caption video, keep it simple

## What it did

1. Took the starter code (commit `a87bb13`) for the before video and the
   current code for the after video, so both run the real game code.
2. Wrote a recorder script that runs the game without a window, using the
   same loop as `main.py` (`handle_event`, `handle_input`, `update`, `render`),
   and saves every frame to an mp4 with ffmpeg at 60 fps.
3. Moved the paddle by faking arrow key presses through
   `pygame.key.get_pressed`, so the paddle still goes through `handle_input`.
   The replay and quit keys (3, Q) are sent as real `KEYDOWN` events.
4. Set up each scene by placing the ball and removing some bricks, so the
   bugs show up within 10 seconds. The bounces themselves come from the
   game code:
   - the ball hitting the left side of a brick
   - the ball clipping the side of the paddle
   - losing the last life
   - (after only) replaying on Hard and clearing the last brick
5. Video recorded without a window has no sound, so for the after video
   it logged every sound the game played and mixed the game's own tones
   into the audio track at those frames.
6. Checked frames from both videos to confirm each scene shows the bug or
   the fix, then removed the captions and ball trail it had first added.

## Result

- `before.mp4`: 10.0 s, no sound (the starter code has none). The ball
  keeps moving right after hitting the left side of a brick, zig-zags
  through the side of the paddle, and the game freezes on game over with
  the result only printed to the terminal.
- `after.mp4`: 9.45 s with sound. The ball bounces back off the side of the
  brick and gets knocked away by the side of the paddle, then the game over
  screen, a replay on Hard, the win screen and quitting with Q.
