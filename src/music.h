/* The music: every song on, shuffle, the now-playing card (music.c). */
#ifndef AR_MUSIC_H
#define AR_MUSIC_H

/* From the wrappers in recomp_manual.c, on the game's thread. */
void ar_music_all_on(void);         /* after the playlist is built (sub_00075F30) */
void ar_music_pick(void);           /* the next-song pick's count query (sub_00077C90) */

/* Watch for songs starting, for the now-playing card. Once the game's memory
 * is set up. */
void ar_music_start(void);

#endif
