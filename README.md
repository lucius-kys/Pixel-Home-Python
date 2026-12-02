# Pixel Home

A five-level, side-scrolling platform game made with Python and Pygame. It uses
the supplied anime character sprites and pixel landscape, plus drawn scenery
and generated sound effects. The source is kept in one beginner-friendly file;
level layouts are near the top of `main.py` and are simple Python data.

## Run on Windows

1. Install Python 3 from [python.org](https://www.python.org/downloads/) and
   enable **Add Python to PATH** in the installer.
2. Open this folder in VS Code, then open **Terminal → New Terminal**.
3. Install Pygame once:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Start the game:

   ```powershell
   python main.py
   ```

If `python` is not recognized, try `py -m pip install -r requirements.txt` and
`py main.py`.

## Controls

- **Right Arrow**: move forward
- **Left Arrow**: move backward
- **Up Arrow**: jump
- **R**: restart after a fall/hazard (or restart while paused)
- **Escape**: pause/resume
- **M**: mute/unmute sound
- **Enter**: confirm menu selections and continue after a level
- **Q** in pause menu: return to main menu
- **Graphics** on the main menu: press Enter to cycle Low, Medium, and High
- **C** or the **CODE** button in the top corner: open the password popup

Naruto is the fixed main character; players cannot rename him. Click or tap a
menu option to select it, or use Up/Down and Enter. Pause and level prompts can
also be selected by clicking/tapping their highlighted rows. After flight is
unlocked with the supplied password, Up/Down fly vertically and Left/Right
still move through the level.

The game targets 120 FPS on Medium and 144 FPS on High (the computer may run
below that, depending on its hardware). Low targets 60 FPS and draws fewer
background layers. Backgrounds use chunky pixel scaling in Low and Medium;
High keeps finer pixels and adds more hills, clouds, ripples, and grass. Jump
input is buffered briefly and includes a tiny ledge grace period.

Levels 3 and 4 have little guards patrolling on the ground. Touching a guard
costs five coins and gives a brief shield if you have enough. With fewer than
five coins, touching a guard causes a death and you can restart the level.

## How it works

`Player` owns the character position and velocity. Each frame, the game applies
gravity, moves the character, and checks it against solid ground/platform
rectangles. Coins use rectangle overlap, while spikes use a small triangle-shaped
pixel mask so their hit area follows the visible spike. The camera follows the
player while scenery moves at different speeds to create parallax.

The `LEVELS` list at the top of `main.py` contains each level's colors, floor,
length, gaps, platforms, coins, spikes, and Level 3/4 ground guard patrols.
Coordinates are measured in pixels from the left edge of the level. Keep every gap around 145 pixels or narrower
for a jump that is comfortable with the current physics. The first raised
platform in Level 1 is slightly higher than before and remains jumpable. Level
5's `home` flag draws the destination house and Hinata's welcome sprite. The
supplied Naruto sprite is the fixed hero design; `Player.draw` handles facing,
movement bob, jumping, and falling. If the prepared image is unavailable, a
simple drawn character is used as a fallback.

Progress is stored in `pixel_home_save.txt` beside the game. It records the
unlocked level and total coins; Naruto's name stays fixed. A fresh start clears
the coin count; **Load Game** resumes the saved level.

## Art files

Original supplied images and GIFs are kept in `assets/source/`. Ready-to-use
transparent PNG portraits and animation frames are in `assets/prepared/`, so
the game does not need an image-processing package. If you replace a source
JPG or an extracted PNG frame in `assets/running_frames/` or `assets/anime_frames/`,
run `python prepare_assets.py` to regenerate the prepared PNGs. Naruto's sprite
appears on the menu and in gameplay, the sticker GIF animates the guards, Hinata
waits by the final home, and the clean purple night background scrolls behind
the menu and Moonlit Marsh.
