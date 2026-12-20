/*
 * The music: every song on, shuffle, and the now-playing card.
 *
 * When its sound starts, once a session, the game builds its playlist
 * (sub_00075F30): one 12-byte entry per song of every soundtrack,
 * { soundtrack, song, on }, at [0x21B920], [0x21B91C] of them. It puts on
 * only the songs of the soundtrack it selects there, its own "Inline
 * Soundtrack", so the songs our import adds (soundtracks in ST.DB, main.c)
 * started off and played only once switched on in the pause menu's playlist
 * (Sound Options, then the right trigger). Here every song starts on. What
 * the player switches off there stays off until the game is closed, as the
 * game keeps it; nothing of it is saved.
 *
 * Picking the next song (sub_00076950): with no song asked for
 * ([0x1D8770] = -1), it starts the level's first song or moves on to the
 * next song that is on, if moving on is what it does ([0x1D8778]; else it
 * repeats the song). It asks how many songs there are first (sub_00077C90,
 * message 5, called from 0x76BEF). Shuffle answers that call by asking for
 * a song itself, chosen at random from those that are on and not yet played,
 * so the game takes its "song asked for" path and plays that.
 *
 * The card: a thread watches the song playing ([0x1F3D34], an index into
 * the playlist) and shows each new one's title. A song's name is at
 * soundtrack + 0x4C + song * 0x80 (the game's own getter, 0x781F6), which
 * main.c maps back to the whole title and artist.
 */
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "gen/recomp_types.h"
#include "game_options.h"
#include "tuning.h"
#include "music.h"

extern int ar_song_lookup(const WCHAR *name, char *title, size_t tn, char *artist, size_t an);

#define PLAYLIST       0x21B920u
#define PLAYLIST_COUNT 0x21B91Cu
#define SONG_ASKED     0x1D8770u
#define SONG_ENDED     0x1D8774u
#define MOVES_ON       0x1D8778u
#define SONG_PLAYING   0x1F3D34u
#define LEVEL          0x1E9FA4u
#define MAX_SONGS      1024

static uint8_t s_played[MAX_SONGS];     /* shuffle: played since the last round */
static uint32_t s_rng;

static int playlist(uint32_t *list)
{
    uint32_t n = MEM32(PLAYLIST_COUNT);
    *list = MEM32(PLAYLIST);
    return *list && n <= MAX_SONGS ? (int)n : 0;
}

void ar_music_all_on(void)
{
    uint32_t list;
    int i, n = playlist(&list);
    for (i = 0; i < n; i++)
        MEM32(list + i * 12 + 8) = 1;
    fprintf(stderr, "[MUSIC] playlist: %d songs, all on\n", n);
}

static uint32_t rnd(void)
{
    if (!s_rng)
        s_rng = GetTickCount() | 1;
    s_rng ^= s_rng << 13;
    s_rng ^= s_rng >> 17;
    s_rng ^= s_rng << 5;
    return s_rng;
}

void ar_music_pick(void)
{
    uint32_t list, now;
    int n = playlist(&list), i, left = 0, pick, first;
    if (!n || !ar_music_shuffle() || MEM32(SONG_ASKED) != 0xFFFFFFFFu)
        return;
    now = MEM32(SONG_PLAYING);
    first = now == 0xFFFFFFFFu;
    if (!first && !MEM8(MOVES_ON))
        return;                         /* set to repeat the song */
    for (i = 0; i < n; i++)
        if (MEM32(list + i * 12 + 8) && !s_played[i] && (uint32_t)i != now)
            left++;
    if (!left) {                        /* every song has played: a new round */
        memset(s_played, 0, sizeof s_played);
        for (i = 0; i < n; i++)
            if (MEM32(list + i * 12 + 8) && (uint32_t)i != now)
                left++;
        if (!left)
            return;                     /* one song on, or none: the game's own way */
    }
    pick = (int)(rnd() % (uint32_t)left);
    for (i = 0; i < n; i++)
        if (MEM32(list + i * 12 + 8) && !s_played[i] && (uint32_t)i != now && pick-- == 0)
            break;
    s_played[i] = 1;
    MEM32(SONG_ASKED) = (uint32_t)i;
    if (!first)
        MEM32(SONG_ENDED) = 0xFFFFFFFFu;    /* as the game's own move to the next song */
}

/* The name the game keeps for a song: 64 bytes, 8-bit text for its own
 * songs; read as UTF-16 if it looks like that. */
static void song_name(uint32_t va, WCHAR out[64])
{
    const uint8_t *p = (const uint8_t *)XBOX_PTR(va);
    int i;
    if (p[0] && !p[1]) {
        memcpy(out, p, 62);
        out[31] = 0;
    } else {
        for (i = 0; i < 63 && p[i]; i++)
            out[i] = p[i];
        out[i] = 0;
    }
}

static DWORD WINAPI watch_thread(LPVOID unused)
{
    uint32_t last_song = 0xFFFFFFFFu, last_list = 0;
    (void)unused;
    for (;;) {
        uint32_t list, now = MEM32(SONG_PLAYING);
        int n = playlist(&list);
        Sleep(200);
        if (!n || now >= (uint32_t)n || (now == last_song && list == last_list))
            continue;
        last_song = now;
        last_list = list;
        if (MEM32(LEVEL) == 7)
            continue;                   /* the tutorial plays no music */
        if (ar_music_titles()) {
            uint32_t track = MEM32(list + now * 12), song = MEM32(list + now * 12 + 4);
            WCHAR name[64];
            char title[128], artist[128];
            if (!track || song >= MEM32(track + 0x48))
                continue;
            song_name(track + 0x4C + song * 0x80, name);
            if (!ar_song_lookup(name, title, sizeof title, artist, sizeof artist)) {
                WideCharToMultiByte(CP_UTF8, 0, name, -1, title, sizeof title, NULL, NULL);
                artist[0] = 0;
            }
            xbox_FramebufferShowNowPlaying(title, artist, 5000);
            fprintf(stderr, "[MUSIC] now playing %d: %s%s%s\n", (int)now, title,
                    artist[0] ? " - " : "", artist);
        }
    }
}

void ar_music_start(void)
{
    HANDLE h = CreateThread(NULL, 0, watch_thread, NULL, 0, NULL);
    if (h)
        CloseHandle(h);
}
