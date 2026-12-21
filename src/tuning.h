/* The game's tuning table: tuning.ini, and the Gameplay tab's assists,
 * cheats and music rows (tuning.c). */
#ifndef AR_TUNING_H
#define AR_TUNING_H

#include <stddef.h>

/* Read the table out of the player's default.xbe (its own values and ranges)
 * and register the Gameplay tab's options. dir is the settings' folder, where
 * tuning.ini and tuning-reference.ini go. Before the settings are loaded. */
void ar_tuning_init(const void *xbe, size_t xbe_size, const char *dir);

/* Put tuning.ini and the options that are on into the loaded game. Once,
 * after its memory is set up and before it runs. */
void ar_tuning_apply(void);

/* Write tuning-reference.ini: every entry, its default and its range.
 * 1 when written. */
int ar_tuning_write_reference(void);

/* The Gameplay tab's Music rows (music.c reads them as it goes). */
int ar_music_shuffle(void);
int ar_music_titles(void);

/* Gameplay > View > Hide HUD (hud.c); F7 sets it too. */
int ar_hud_hidden(void);
void ar_hud_set_hidden(int on);

/* Gameplay > Assists > Practice points (practice.c). */
int ar_practice_on(void);

/* Gameplay > View > Draw distance: 1, 2 or 4 (recomp_manual.c). */
float ar_view_distance_scale(void);

#endif
