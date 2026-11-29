# THPS2X levels (experimental)

This branch is a side experiment: can a level from *Tony Hawk's Pro Skater 2x* run inside *Aggressive Inline*? It can. The Hangar loads as its own Free Skate level, **Mullet Falls**, with its textures, quarterpipes, grinds and wallrides working. It's not part of the main release, and it's rougher than the BMX levels.

Unlike the BMX games, THPS2X isn't a Z-Axis game, so nothing carries over for free. Every mesh, collision face, rail and surface flag is rebuilt into Aggressive Inline's formats by `thps2x_port.py`.

## Running it

You need your own THPS2X disc, extracted, and a dev build of Aggro Royale (`build-menu`, see the main README).

1. `py -3 tools/thps2x/thps2x_port.py <extracted disc> skhan <mod folder> hangar2x` builds the level mod (needs Pillow).
2. `py -3 tools/thps2x/make_menu.py` gives it a Free Skate entry.
3. `tools/thps2x/run_test.ps1 -KeepOpen` starts the dev build with only that mod.

The scripts still have the paths of the machine they were written on (`F:\recomp\Aggressive Inline\...`) at the top; change them to match yours. Nothing from the game is in this branch, and nothing it builds should ever be committed.

## What works

- The whole Hangar, textured, including the separate objects file (`skhan_o`) and the sky
- Quarterpipes and vert, and grinds across joints, once each edge and face got its own grind/vert record (the game writes each edge's own index into its record at load, so shared records broke every joint)
- Wallrides, the crashed Corsair as a ramp, and rails on the signs and lights (barred with invisible rails where THPS draws them on things that aren't solid)
- Its own scene (`HANGAR2X`), so Movie Lot's scripts no longer run over it and crash it

## Still open

- The glass divider and other breakable panes are passable rather than breaking (`THPS_GLASS=1` tries the game's own Glass class; they turned solid but didn't break)
- A couple of edge railings aren't grindable yet, and a few spots still let you drop through at speed
- Only the Hangar so far

## The other scripts

Bring-up and test helpers. `play.py`, `goto.py`, `roam.py`, `trace.py` and friends drive the game hands-free and read the skater's position (guest 0x20C530) for bot testing. `lipshow.py`, `chains.py`, `edgelog.py` and the `*_probe.py` scripts inspect the built geometry. `render*.py` and `view.py` draw preview images of the level.

## Credit

The THPS2X file formats (`.psx`, `.trg`) are from [JayFoxRox/thps2-tools](https://github.com/JayFoxRox/thps2-tools) (MIT). The `.DDM` mesh layout was worked out from the files. The code here is our own.
