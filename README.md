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
  <a href="https://github.com/AsukaNeo/aggro-royale/releases/latest"><b>Download</b></a>
  &nbsp;·&nbsp; <a href="#getting-started">Getting started</a>
  &nbsp;·&nbsp; <a href="#settings">Settings</a>
  &nbsp;·&nbsp; <a href="CHANGELOG.md">Changelog</a>
  &nbsp;·&nbsp; <a href="https://github.com/AsukaNeo/aggro-royale/issues/new/choose">Report a bug</a>
  &nbsp;·&nbsp; <a href="#more-ports">More ports</a>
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

## Status

- ✅ Career, challenges and Free Skate, menus, audio, controller with rumble, keyboard
- ✅ GPU renderer (Vulkan, or Direct3D 11) in widescreen, with the render resolution adjustable while you play
- ✅ Optional frame generation up to your display's refresh rate (120 Hz and up)
- ✅ Everything unlocked from a fresh save (can be turned off), and saves kept next to the game
- ✅ A settings menu laid out like a PC game's own: windowed, borderless or fullscreen at your monitor's resolutions (see [Settings](#settings))
- ✅ Bonus levels and music from the BMX games (rough spots, see above)
- 🚧 A couple of effects aren't right yet: the level-up glow, blood from falls
- ⛔ No online play, and none planned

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

## Controls

Any Xbox-style controller works and plays as player 1, and so do the DualShock 4 and DualSense. On the keyboard: **Enter** = Start, **Z X C V** = A B X Y, **WASD** to move, **arrow keys** for the d-pad.

| Key | Action |
|---|---|
| F10, or Back+Start | Settings menu |
| Alt+Enter or F11 | Windowed, or back to Borderless / Fullscreen |
| F12 | Screenshot |
| F7 | Hide the HUD, or show it again |
| F5 / F6, or Back+Left / Back+Right on the d-pad | Keep a spot / go back to it, with **Practice points** on (Gameplay tab) |

## Settings

Press **F10**, or **Back+Start** on the pad, at any time. The settings sit under seven tabs (Q/E, Tab or the bumpers switch them), each with a line explaining what it does, and the mouse works too.

<p align="center">
  <img src="docs/images/settings-display.png" alt="The settings menu, Display tab" width="820">
</p>

**Display**
- **Display mode**: Windowed, Borderless or Fullscreen. Fullscreen switches your monitor to the resolution you pick. Alt+Tab gives your desktop back, and it switches again when you return.
- **Monitor**: the monitor the game shows on, numbered as Windows numbers them.
- **Resolution**: every resolution your monitor offers, at its highest refresh rate. After a change the game asks whether to keep it, and goes back by itself after 15 seconds.
- **VSync**, **Scale** (fit, integer or stretch), **Widescreen** with its **Aspect ratio** (16:9, 16:10 or 21:9 ultrawide; menus stay 4:3 and the HUD keeps to the screen edges), **Field of view** (up to 40% wider than the game's own), **Frame generation** and an **FPS counter**.

**Graphics**: the **renderer** (Vulkan, the default, or Direct3D 11 on the GPU, or the console's own way), **render resolution** up to 8x the Xbox's, changed while you play, **anisotropic filtering** up to 16x, **HUD and menu upscaling** (the game's 2D art redrawn 2x or 4x larger with Super-xBR, so it stays sharp at high resolutions), **sharpening** (AMD FidelityFX CAS), **brightness**, **anti-aliasing** (FXAA or SMAA), a **shader** (RetroArch presets through [librashader](https://github.com/SnowflakePowered/librashader): CRT looks, scanlines, sharpening, AMD FSR and NVIDIA NIS), and the filter used to scale the picture, including AMD FSR 1.

**Controls**: **rumble**, an extra **stick dead zone** for worn sticks, **square stick**, which stretches a modern pad's diagonals to the corners the way the original Xbox pad reached them, and **PlayStation pads**: DualShock 4 and DualSense work directly, by USB or Bluetooth, with rumble (Auto, the default, ignores them while an Xbox pad, Steam Input or DS4Windows is connected, so one pad never counts twice). The PS button opens the settings menu.

**Gameplay**: off by default except Song titles, and they take effect as you play (the perfect-balance cheats from your next trick). They are kept with the settings, never in your saves.
- Assists: **Refill empty juice** (an empty meter refills to half instead of ending a career run), **Juice drain** (normal, half, none, or refills: the meter slowly fills back up, as the game's own juice cheat does) **Keep juice in a crash** and **Practice points**: F5 (or Back and left on the d-pad) keeps the spot where you are skating, and F6 (or Back and right) takes you back to it, standing still and facing the same way, to try a line again. In a grind, manual, handplant or wall ride it waits for the trick to end.
- Cheats: **Perfect grind**, **Perfect manual**, **Perfect handplant**, **Super spin** and **Low-gravity wall ride**.
- Music: **Shuffle** (the songs in a random order, each once before any repeats) and **Song titles** (on by default: the song and its artist in the corner for a few seconds when one starts).
- View: **Draw distance**: the level's own, Far (twice it) or Farthest (four times), with the fog moved out to match. It counts from the next level, and shows most in the big outdoor levels. **Hide HUD** (or F7 as you play) takes away the juice meter, the score and the trick names for clean screenshots; the pause menu still shows.
- **Write tuning list**: see [Tuning](#tuning).

**Mods**: your **texture packs**, each switched on or off as you play, **Dump textures** and **Open texture packs folder** (see [Texture packs](#texture-packs)).

**System**: **master volume**, **pause in background** (the game and its sound stop while the window is in the background or minimised), **skip intro movies** (straight to the title screen), **screenshot**, **save settings** and **exit**.

The display changes wait for "Apply display changes", as in Windows' own display settings, and settings that only take effect when the game starts offer a restart. Everything is saved in `aggroroyale.ini` next to the exe:

```ini
[display]
mode=windowed          ; windowed, borderless or fullscreen
monitor=               ; \\.\DISPLAY2 and so on; empty is the primary monitor
resolution=desktop     ; WxH for fullscreen, e.g. 1920x1080, or desktop
pause_on_focus_loss=1  ; 0 keeps the game running in the background
```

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

#### Packs made for the PS2 version

A texture pack made for PCSX2 (the PS2 version, SLUS-20327) can be converted. Its images are named for the PS2's texture memory, so they're matched to ours by picture instead. This needs the project built from source (see [Build it yourself](#building-it-yourself)), which also builds `ddsdecode.exe`, and Python 3.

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

## More ports

The other Xbox games I've recompiled to run natively on Windows. Each one
needs your own copy of the game.

| Port | Plays |
|---|---|
| [Exonerated](https://github.com/AsukaNeo/Exonerated) | *Deathrow* |
| [Famous Biker 2](https://github.com/AsukaNeo/famous-biker-2) | *Dave Mirra Freestyle BMX 2* |
| [BMX After Dark](https://github.com/AsukaNeo/bmx-after-dark) | *BMX XXX* |
| [AgesGT Offline](https://github.com/AsukaNeo/agesgt-offline) | *Sega GT Online* |
| [Titanium Legion](https://github.com/AsukaNeo/titanium-legion) | *Steel Battalion* (alpha in progress: the first mission plays) |
| [IronWing](https://github.com/AsukaNeo/ironwing) | *GunValkyrie* (beta) |
| [Swords to a Gunfight 2](https://github.com/AsukaNeo/swordstoagunfight2) | *Unreal Championship 2* (beta) |

All of them, new ones included, are listed at
[github.com/AsukaNeo](https://github.com/AsukaNeo). In the game,
**Settings > About** has the same links.

## Credits

- **[xboxrecomp](https://github.com/sp00nznet/xboxrecomp)** by sp00nz and contributors, the base this project is built on
- **[xemu](https://github.com/xemu-project/xemu)**, the reference for Xbox hardware behaviour (see [NOTICE](NOTICE))
- **[Exonerated](https://github.com/AsukaNeo/Exonerated)**, the *Deathrow* port this one follows
- A professional coder's input throughout

## Support

If you'd like to support this and the other ports, you can buy me a coffee on
[Ko-fi](https://ko-fi.com/asukaneo).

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
