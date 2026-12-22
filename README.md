<p align="center">
  <img src="assets/aggro-royale-logo.png" alt="Aggro Royale" width="720">
</p>

<p align="center">
  <b><i>Aggressive Inline</i> for the original Xbox, recompiled to run natively on Windows.</b><br>
  You bring your own copy of the game.
</p>

<p align="center">
  <a href="https://github.com/AsukaNeo/aggro-royale/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/AsukaNeo/aggro-royale?label=download&color=c8102e"></a>
  <img alt="Platform: Windows" src="https://img.shields.io/badge/platform-Windows-blue">
  <img alt="Original: Xbox" src="https://img.shields.io/badge/original-Xbox-107C10">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-lightgrey"></a>
</p>

<p align="center">
  <a href="https://decompbuddy.com/games/aggressive-inline-aggro-royale-xbox"><img alt="Listed on Decomp Buddy" src="https://decompbuddy.com/badge.svg"></a>
  <a href="https://decompbuddy.com/games/aggressive-inline-aggro-royale-xbox?install"><img alt="Install With Decomp Buddy" src="https://decompbuddy.com/install-button.svg"></a>
</p>

<p align="center">
  <a href="#getting-started">Getting started</a>
  &nbsp;·&nbsp; <a href="#controls-and-settings">Settings</a>
  &nbsp;·&nbsp; <a href="CHANGELOG.md">Changelog</a>
  &nbsp;·&nbsp; <a href="https://github.com/AsukaNeo/aggro-royale/issues/new/choose">Report a bug</a>
  &nbsp;·&nbsp; <a href="#more-from-me">More from me</a>
  &nbsp;·&nbsp; <a href="https://ko-fi.com/asukaneo">Support on Ko-fi</a>
</p>

> [!NOTE]
> Version 1.1. The game plays from start to finish: career, challenges and Free
> Skate. The optional bonus levels still have rough spots. If you hit something,
> please [open an issue](https://github.com/AsukaNeo/aggro-royale/issues/new/choose).

## About

*Aggressive Inline* (2002) is Z-Axis's inline skating game, and one of the best of its era. **Aggro Royale** turns its Xbox code into C and compiles it for a modern PC, so it runs natively, no emulator, with widescreen, higher resolutions and smoother frame rates on top. If you also own *Dave Mirra Freestyle BMX 2* or *BMX XXX*, their levels and music can come along too. Bring your own copies: nothing from any game is included here.

## New levels, for the first time since 2002

For the first time since 2002, you can play **new levels** in *Aggressive Inline*. Give the setup your own disc images of *BMX XXX* and *Dave Mirra Freestyle BMX 2*, and it builds a **plus version** of *Aggressive Inline*: their maps join Free Skate, and their songs join the game's soundtrack, as bonus features.

- **18 bonus levels in Free Skate**: 10 from *Dave Mirra Freestyle BMX 2* (Woodward, Airport, Cloverleaf, Commercial, Devils Peak, Galloon, Greenville, Swamp Trail, Train Yard, Venice Beach) and 8 from *BMX XXX* (Rampage Park, The Dam, Mnco, Mullaly, Launch Pad, Sheep Farm, Syracuse, Root)
- **38 bonus songs**: both games' soundtracks, each as its own soundtrack in the music menu, and all of them in the playlist from the start
- Either game on its own works too, and the setup can take its extras out again

> [!WARNING]
> **The bonus features are still rough in places.** These levels were never designed for *Aggressive Inline*. They work because all three games share Z-Axis's engine, and they are still a lot of fun to skate around, but expect rough spots: grinds feel a little different, a few places let you fall out of the level, and there are no challenges or characters on them.

## What you get

Career, challenges and Free Skate play from start to finish, with menus, audio
and rumble.

### Enhancements

- Widescreen, with the render resolution changed while you play
- Optional frame generation up to your display's refresh rate
- Windowed, borderless or fullscreen at your monitor's resolutions
- Everything unlocked from a fresh save (can be turned off), and saves kept next to the game
- Bonus levels and music from the BMX games (see above)
- HD textures: the PS2 versions' community HD packs work as downloaded, on the BMX levels too (see [HD texture packs](#hd-texture-packs-made-for-the-ps2-versions))

### In progress and known issues

- A couple of effects aren't right yet: the level-up glow, blood from falls
- The bonus levels have rough spots (see above)
- No online play, and none planned

## Getting started

### What you need

- *Aggressive Inline* for the original Xbox, **North American release** (version 1), as a disc image (`.iso`) or its files (`default.xbe` and the `media` folder)
- Optional: *Dave Mirra Freestyle BMX 2* and/or *BMX XXX* for the original Xbox (North American), the same way
- Windows 10 or 11, 64-bit, and a graphics card with Vulkan 1.3 or Direct3D 11

### Setting it up

Run **`aggro_setup.exe`**. If your games sit next to it, it finds them on its own; if not, point each row at the game's folder or disc image.

<p align="center">
  <img src="assets/setup.png" alt="The setup window" width="560">
</p>

- **Aggressive Inline** is the one you need. The setup checks it's the right release before copying anything. A disc image gets unpacked into a `game` folder; a folder is just used where it is.
- **Dave Mirra Freestyle BMX 2** and **BMX XXX** are optional. Tick one and its levels and music are converted into the `mods` folder. Changed your mind? Untick it and press Build again.

Press **Build**, then **Play**. (If you only want plain *Aggressive Inline*, you can skip the setup: `aggro_royale.exe` asks for your copy the first time.) For scripts: `aggro_setup --build --ai <game> --dm2 <game> --xxx <game>`, with `--no-dm2` or `--no-xxx` to take one out.

## Controls and settings

Any Xbox-style controller works, and so do the DualShock 4 and DualSense, with rumble. The keyboard works too.

Press **F10** (or **Back+Start** on a pad) at any time for the settings menu. Everything is there, including the controls for your pad or keyboard, and it's saved in `aggroroyale.ini` next to the game. **F11** switches between windowed and fullscreen, and **F12** takes a screenshot. **F7** hides the HUD, and **F5** / **F6** keep a spot and go back to it when Practice points is on.

## Tuning

The game still has its developers' tuning table in it: 405 values for gravity, jumping, grind balance, the camera, scoring, rumble and more. To change some, put a `tuning.ini` next to `aggroroyale.ini`:

```ini
[Physics]
Gravity = 50
Jump = 20

[Scoring: Juice]
Max Juice Degradation/sec = 1
```

It's read when the game starts. Each value is kept within the range the developers gave it, and lines the game doesn't know are skipped (the log says which). Without the file, nothing changes.

For the full list, choose **Write tuning list** on the Gameplay tab, or run `aggro_royale.exe --tuning-list`. That saves `tuning-reference.ini`, with every entry, its default and its range, read from your own copy of the game. Copy the lines you want into `tuning.ini`, without the `;` in front.

Good to know:
- Some entries do nothing, because the finished game no longer reads them.
- The camera's `FOV` shows from the next level, and each level sets its own `Far Clip`, so a `Far Clip` line has no effect.
- A few names appear twice in one category, because the game cut them short. The second is written with `#2` after it.
- A Gameplay option that is on wins over `tuning.ini`. Switched off, your `tuning.ini` value comes back.

## Mods

Anything in a `mods` folder next to the game is laid over the game's own files: put a file at `mods/<your mod>/media/...` and it replaces the game's file at that path. Mods load in name order, and starting a folder's name with `_` switches it off.

A mod can also add music (a `soundtrack.txt` listing its songs) or Free Skate levels (a `levels.txt`). That's how the BMX extras work. If you're curious how their levels were made to run in *Aggressive Inline*, see [docs/porting-levels.md](docs/porting-levels.md).

### Texture packs

A texture pack is a folder in `texture_packs` next to the exe, full of PNG (or DDS) images that replace the game's textures, at any resolution. Each image is named for the texture it replaces. To find the names, switch on **Dump textures** on the Mods tab and play: every texture the game shows is saved once to `texture_dump`, already named. Edit or redraw the ones you want, put them in a folder under `texture_packs`, and the pack is listed on the Mods tab at the next start. Switching a pack on or off there takes effect at once.

#### HD texture packs made for the PS2 versions

Community HD texture packs made for the PS2 versions in PCSX2 work as they are, with nothing to convert. The game ships `texture_maps.txt`, which says which pack image replaces each of its textures. There are three packs, and the imported BMX levels use the last two:

| Pack | PS2 serial | Covers |
|---|---|---|
| [*Aggressive Inline*](https://www.mediafire.com/file/5dqv5zhmnyeo3zb/Aggressive_Inline.7z/file) by Bl4ckH4nd | SLUS-20327 | The game's own levels |
| [*Dave Mirra Freestyle BMX 2*](https://www.mediafire.com/file/14jk0oolynppq79/Dave_Mirra__Freestyle_BMX_2.7z/file) by Bl4ckH4nd | SLUS-20159 | The Dave Mirra 2 levels |
| [*BMX XXX*](https://gbatemp.net/threads/bmx-xxx-pcsx2-hd-texture.665814/) by mvp899 (download in the description of the video the thread links) | SLUS-20415 | The BMX XXX levels |

1. Download a pack and unpack it into a folder of its own under `texture_packs`. The folder layout inside doesn't matter. **Open texture packs folder** on the Mods tab takes you there.
2. Start the game and switch the pack on in the Mods tab.

Put in as many of the three as you have. Together they replace about 2,700 textures. A texture without a clear match in the packs keeps its original look. The packs aren't part of Aggro Royale; thanks to their makers for them.

`texture_maps.txt` was made with [`tools/hdpack_match.py`](tools/hdpack_match.py). It matches each texture to the pack image that looks the same, checking shape, colour and structure, and refuses anything unclear.

#### Converting a pack yourself

The older route still works for a pack the map doesn't cover. It converts the pack into a folder of images named for our textures. This needs the project built from source (see [Build it yourself](#building-it-yourself)), which also builds `ddsdecode.exe`, and Python 3.

1. Switch on **Dump textures** and play the levels and menus you want covered. Each texture the game shows is saved once to `texture_dump`.
2. Convert the pack (a `.zip` or its `replacements` folder):
   ```bash
   py -3 tools/pcsx2_texpack.py <pack.zip> build/Release/texture_dump "build/Release/texture_packs/<pack name>"
   ```
3. Start the game and switch the pack on in the Mods tab.

Each Xbox texture is matched to the pack image that looks the same at 8x8 with the same shape, then checked again at 32x32 (busy pictures, like a font and a streaky wall, can blur to the same 8x8), and written as a PNG with the PS2's half-strength alpha doubled. Textures under 16 pixels are left alone. Running it again after dumping more levels adds their matches.

## Building it yourself

You need [Build Tools for Visual Studio 2022](https://visualstudio.microsoft.com/downloads/#build-tools-for-visual-studio-2022) with **Desktop development with C++**, [Python 3.8+](https://www.python.org/downloads/) and [Git for Windows](https://git-scm.com/download/win).

1. Clone this repository, and next to it the toolkit at its supported version, with this project's patch:
   ```bash
   git clone --branch v0.19.0 https://github.com/sp00nznet/xboxrecomp.git
   cd xboxrecomp && git apply ../aggro-royale/patches/xboxrecomp-local.patch
   ```
2. Put your game in `aggro-royale/game` (`default.xbe` and its `media` folder).
3. In Git Bash, in `aggro-royale`: `./lift.sh` turns the game's code into C in `src/recomp/gen/`. It is made from your copy and never committed.
4. `cmake -S . -B build -A x64`, then `cmake --build build --config Release`. The Vulkan SDK isn't needed: without it, the first configure downloads the Vulkan headers and glslang.
5. Run `build/Release/aggro_setup.exe`, then `build/Release/aggro_royale.exe`.

For testing, `./run.sh <name>` runs the build with its log in `logs/<name>.log` and lists any crashes or missing functions it hit. The other scripts are described in [tools/README.md](tools/README.md).

## More from me

All of my other ports are listed on my [GitHub page](https://github.com/AsukaNeo).
If you'd like to support them, you can buy me a coffee on
[Ko-fi](https://ko-fi.com/asukaneo).

## Credits

- **[xboxrecomp](https://github.com/sp00nznet/xboxrecomp)** by sp00nz and contributors, the base this project is built on
- **[xemu](https://github.com/xemu-project/xemu)**, the reference for Xbox hardware behaviour (see [NOTICE](NOTICE))
- **[Exonerated](https://github.com/AsukaNeo/Exonerated)**, the *Deathrow* port this one follows
- A professional coder's input throughout

## AI assistance

AI (**Claude Opus 5.5**) was used as a development assistant for the intensely time-consuming recompilation work, to make this project a reality sooner. Human-made decompilation projects are the gold standard. View the use of AI in this project in whatever way feels most appropriate to you.

## Legal

Aggro Royale is an unofficial, free fan project. It isn't affiliated with,
endorsed by or sponsored by Acclaim, Z-Axis or Microsoft. *Aggressive Inline*, *Dave Mirra Freestyle BMX 2*, *BMX XXX* and Xbox belong to their owners
and are named only to say what this works with. No logo, box art or other
artwork from the games is used; the Aggro Royale logo was made for this project.

**This repo** holds no game code, data or assets: only original source,
scripts and a patch against xboxrecomp.

**The download** holds the program and its setup, which contain code translated
from the game's executable, and no textures, models, sound, music, movies,
levels or disc files. The optional bonus levels and music are converted by the setup from your own
copies of those games. It does nothing without your own copy of the game,
which it checks at every start. Please don't ask for game files or disc images,
and don't share them.

The MIT licence ([LICENSE](LICENSE), [NOTICE](NOTICE)) covers this project's
own code. The software comes as is, without warranty of any kind.

<p align="center">
  <img src="assets/asukaneo-mark.png" alt="AsukaNeo" width="96">
</p>
