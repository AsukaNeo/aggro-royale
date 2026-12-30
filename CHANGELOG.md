# Changelog

What changed in each download. The [Releases](https://github.com/AsukaNeo/aggro-royale/releases)
page has the zips.

## 1.3.0 (2026-12-30)

- **New menus.** The title card is a list on a slanted panel with the logo on
  the right: Play, Update (when there is one), Settings, More Ports and Exit
  to Windows. The settings tabs run across the top, so LB and RB move left and
  right along them. The text fits itself to the window, and the settings are
  regrouped.
- Changes made in game are saved when you close the menu.
- Fixed the title card being skipped when Enter or A was still held from
  starting the game, and keys pressed quickly in the menus getting lost.
- The About tab shows every row again; the last ones had been cut off.
- **F10 and Back+Start open the settings from the title card** too, not only in
  play.
- **Starts on a clean Windows.** The Microsoft runtime files the game needs are
  now in the zip.
- Fixed a rare black screen or freeze at start-up, and sound that could clip
  when many voices played at once.
- A damaged disc image is now refused with a message, instead of leaving files
  out.
- Can be set up and updated by RecompLauncher. Started from there, the game
  leaves updates to it.
- On Intel graphics, a workaround for small light squares flickering on some
  surfaces. Not tested on an Intel card yet.

## 1.2.2 (2026-12-25)

- **Fixed short freezes on Vulkan.** Saving the shader cache could hold the
  picture for up to a second; it's now done in the background.
- **Sound filters follow the game.** The game's own low-pass and equalizer
  settings are applied.
- **Fixed a possible sound freeze** when a sound stopped at just the wrong
  moment, and made 3D sound take less CPU time.
- **Steadier long sessions.** The game's memory could run out of bookkeeping
  after tens of thousands of small allocations.
- Several smaller kernel and audio fixes from upstream toolkit work.

## 1.2.1 (2026-12-24)

- **Ultrawide and field of view work in levels.** The Widescreen, Aspect and
  Field of view settings only reached the menus. In a level the picture kept
  the game's own shape, stretched to fit the window (21:9 looked squashed),
  and a raised field of view did nothing. Both now apply in every level.
  ([#1](https://github.com/AsukaNeo/aggro-royale/issues/1),
  [#2](https://github.com/AsukaNeo/aggro-royale/issues/2))
- **Less pop-in at the sides of a wide view.** The game only draws what it
  thinks is on screen, and it was still working that out for its own narrower
  view. It now uses the widened one. At ultrawide aspects or a high field of
  view, a few objects can still pop in at the sides or in the distance,
  most of all in Industrial.
- **Snow and sparks keep their shape.** Civic's snow and other small effects
  were stretched sideways and too big at wide aspects or with the field of
  view raised.
- **Update button.** The title card shows when a newer release is out and can
  download and install it for you, keeping your settings. Settings > System >
  Updates: Notify (the default), Auto or Off.
- **Sharper HUD and menus** when the HUD upscaling setting is on: it now
  covers the HUD, menu and font textures in play, not only some of them.
- **Fewer hitches on Vulkan.** The game's graphics pipelines are remembered
  on your PC and built in the background at the next start.
- Six kernel and audio fixes from upstream toolkit work.

## 1.2.0 (2026-12-22)

- **HD textures.** The community HD texture packs made for the PS2 versions in
  PCSX2 now work as downloaded. Unpack a pack into its own folder under
  `texture_packs`, then switch it on in the Mods tab. Nothing needs
  converting. The *Aggressive Inline* pack covers the game's own levels, and
  the *Dave Mirra Freestyle BMX 2* and *BMX XXX* packs cover the levels
  imported from those games. Together they replace about 2,700 textures, and a
  texture without a clear match keeps its original look. The packs aren't
  included: the README links each one and credits its maker. The game ships
  `texture_maps.txt`, which says which pack image replaces each texture.
- **Logs for bug reports survive a restart.** Each start moves the previous
  `xbox_kernel.log` into `logs`, keeping the last 20.
- **The screen stays awake while you play.** Windows no longer blanks the
  screen or sleeps during pad-only play or long movies.
- Two toolkit fixes from upstream: files opened for reading are shared with
  other programs, and the audio thread runs at the highest priority.

## 1.1.2 (2026-12-21)

- **Smoother motion with frame generation off.** The game times each frame and
  moves the world by that amount. On a PC the frames were read a little late
  and unevenly, so each step was a slightly different size: turns and camera
  pans juddered, and the game ran a few percent fast. The game's frame timer
  now counts whole vblanks, as on the console, so every frame steps the same
  amount.

## 1.1.1 (2026-12-21)

- **Song titles show the artist for the game's own songs too.** *Aggressive
  Inline* names its own songs without their artists; the card now adds
  them (two, "An Idea for a Movie" and "Track 13", are still unknown).
- *Paranoid* from *Dave Mirra 2* is credited to Ozzy Osbourne, as that game
  credits it. Run `aggro_setup.exe` again to update an import made before.

## 1.1.0 (2026-12-20)

- **Every song plays.** The imported *Dave Mirra 2* and *BMX XXX* songs are
  in the playlist from the start, beside the game's own, instead of waiting
  to be ticked in the pause menu (Sound Options, then the right trigger,
  where you can still switch any off).
- **Shuffle** and **song titles** on the Gameplay tab. Shuffle plays the
  songs in a random order, each once before any repeats. Song titles (on by
  default) shows each song and its artist in the corner when it starts.
- **Practice points**, on the Gameplay tab: F5, or Back and left on the
  d-pad, keeps the spot where you are; F6, or Back and right, takes you back
  to it, standing still and facing the same way.
- **Draw distance**, on the Gameplay tab: the level's own, twice it or four
  times, with the fog moved out to match.
- **Hide HUD**, on the Gameplay tab or **F7** as you play: no juice meter,
  score or trick names, for clean screenshots. The pause menu still shows.
- **Juice drain** gains **Refills**: the meter fills back up slowly, as the
  game's own juice cheat does.

- **Gameplay tab in the settings**, everything off by default and switched
  on or off as you play. Assists: refill empty juice instead of ending the
  run, a slower or no juice drain, and keep your juice in a crash. Cheats:
  perfect grind, manual and handplant, super spin and low-gravity wall ride.
  They are kept in `aggroroyale.ini`, never in your saves.
- **`tuning.ini`**: change any of the 405 values in the game's own tuning
  table (gravity, jump, grind balance, camera, scoring and so on) by putting
  them in a `tuning.ini` next to the settings. **Write tuning list** on the
  Gameplay tab, or `aggro_royale.exe --tuning-list`, saves every entry with
  its default and range, read from your own copy of the game.

## 1.0.0 (2026-12-13)

The first full release. Everything since 0.9.3-beta:

- **Vulkan is the default renderer.** It needs a little less of the CPU
  than Direct3D 11, which helps on lower-spec PCs, and it's the way
  towards Linux. Direct3D 11 is still under Settings > Graphics >
  Renderer (`renderer=gpu` in the ini), and the game falls back to it if
  Vulkan won't start. An ini that already says `renderer=gpu`, as every
  ini from a 0.9 release does, keeps Direct3D 11.
- **New menus.** The title card is a row of buttons, and the settings are
  a sidebar of categories with a description of the selected setting
  beside it. Switches and sliders show their state at a glance, and the
  button prompts follow what you're holding: Xbox, PlayStation or the
  keyboard. All of AsukaNeo's ports now share this layout. An About tab
  shows the version and links the other ports and the Ko-fi page.
- **Render scale up to 8x** the Xbox resolution, the most the GPU allows.
- **Sharper HUD and menus at high resolutions.** Settings > Graphics >
  HUD and menu upscaling redraws the game's 2D art 2x or 4x larger with
  Super-xBR, so text and icons no longer look soft at a high render
  resolution. It's done in the background, so nothing stutters.
- **SMAA and FSR 1.** Anti-aliasing now offers SMAA beside FXAA, and the
  window filter adds FSR 1, AMD's upscaler.
- **Brightness setting** on the Graphics tab, 50% to 150%.
- **Seven more shader presets:** crt-hyllian-3d, crt-nobody,
  crt-beans-fast, crt-newpixie-mini, scanlines, adaptive-sharpen and
  NVIDIA NIS. All are permissively licensed.
- **Fewer first-time stutters.** Compiled shaders are kept in a
  `shadercache` folder next to the game (Vulkan keeps its pipelines
  there too).
- **Smoother frame generation.** It picks the motion for each pixel among
  its neighbours and searches at quarter-pixel steps, so edges stay
  sharper and the HUD stays still.
- **Widescreen choices:** 16:9, 16:10 or 21:9, and a wider field of view.
- **Texture packs** in a Mods tab, switched on and off as you play, with a
  texture dump and a converter for PCSX2 packs made for the PS2 version.
- **PlayStation pads** (DualShock 4 and DualSense, by USB or Bluetooth,
  with rumble), **master volume**, **skip intro movies** and **square
  stick**.
- **Dave Mirra 2 level fixes:** clamped panoramas and logos are no
  longer drawn subtractive, blended windows are see-through, decals show
  on their boards, and the white box at the start point is gone.
- **Laptops** with two graphics cards run the game on the fast one.
- **Toolkit v0.19.0**, four fixes to how the game's code is translated
  (from apexJCL's MIT fork), and a guard against a rare sound freeze
  (upstream xboxrecomp PR #402).
- **Settings are kept when you update.** The zip no longer contains
  `aggroroyale.ini`; the game writes one with the defaults the first time
  it starts, so unzipping a new version over the old one leaves your
  settings alone.

## 0.9.3-beta (2026-11-03)

- Fully portable: saves, the Xbox's drives and caches stay in the
  download's folder.
- RetroArch shader presets through librashader: crt-lottes,
  crt-lottes-fast, crt-hyllian and fsr.

## 0.9.2-beta (2026-11-03)

- Smoother frame pacing, including on G-Sync/FreeSync displays.
- Refresh rate setting for Fullscreen.
- Pause in background, on by default.

## 0.9.1-beta (2026-11-01)

- The settings menu laid out like a PC game's: tabs, display mode,
  monitor and resolution with a 15-second safety net, descriptions.
- A theme to match the logo, an icon, and DPI awareness.

## 0.9.0-beta (2026-10-27)

- First public build: career, challenges and Free Skate on the GPU in
  widescreen, with the setup and the bonus levels from the BMX games.
