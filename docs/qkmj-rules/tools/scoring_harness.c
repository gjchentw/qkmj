/* Test entry for the legacy tai calculation (qkmjclient/chkmake.c, 0.94).
 * Reads nothing from the repo at run time: samples are compiled in from
 * samples.inc, which run_samples.py generates. */
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <signal.h>
#include <setjmp.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include "mjdef.h"
#include "curses.h"
#include "qkmj.h"

/* scores copied from the tai[] table in qkmjclient/qkmj.c (index order) */
struct tai_type tai[100] = {
  {"",1,0},{"",1,0},{"",1,0},{"",1,0},{"",1,0},{"",1,0},{"",1,0},{"",1,0},{"",1,0},
  {"",1,0},{"",1,0},{"",1,0},{"",1,0},{"",1,0},{"",1,0},{"",1,0},{"",1,0},
  {"",2,0},{"",2,0},{"",2,0},{"",2,0},{"",2,0},{"",2,0},{"",2,0},{"",2,0},{"",2,0},
  {"",2,0},{"",2,0},{"",2,0},{"",2,0},{"",2,0},{"",2,0},
  {"",3,0},
  {"",4,0},{"",4,0},{"",4,0},{"",4,0},{"",4,0},
  {"",6,0},{"",6,0},
  {"",8,0},{"",8,0},{"",8,0},{"",8,0},{"",8,0},{"",8,0},{"",8,0},
  {"",16,0},{"",16,0},{"",16,0},{"",16,0},{"",16,0},
  {"",2,0}
};
struct card_comb_type card_comb[20];
int comb_num;
int card_owner, card_point, in_kang, turn;

struct sample {
  const char *id;
  int sit, dealer, wind, cont, door, owner, turn, first_round, in_kang, card_point;
  int num;
  char card[17];
  char win;
  int nmeld;
  char meld[5][6];
  char flower[8];
};

#include "samples.inc"

static sigjmp_buf jb;
static void on_alarm(int sig) { siglongjmp(jb, 1); }

int main()
{
  int n = sizeof(samples) / sizeof(samples[0]);
  int s, i, j, make, max_index, max_sum;

  signal(SIGALRM, on_alarm);
  for (s = 0; s < n; s++) {
    struct sample *p = &samples[s];
    int sit = p->sit;

    memset(pool, 0, sizeof(pool));
    memset(card_comb, 0, sizeof(card_comb));
    comb_num = 0;
    info.wind = p->wind;
    info.dealer = p->dealer;
    info.cont_dealer = p->cont;
    info.base_value = DEFAULT_BASE;
    info.tai_value = DEFAULT_TAI;
    card_owner = p->owner;
    turn = p->turn;
    in_kang = p->in_kang;
    card_point = p->card_point;
    pool[sit].num = p->num;
    for (i = 0; i < p->num; i++) pool[sit].card[i] = p->card[i];
    pool[sit].out_card_index = p->nmeld;
    for (i = 0; i < p->nmeld; i++)
      for (j = 0; j < 6; j++) pool[sit].out_card[i][j] = p->meld[i][j];
    for (i = 0; i < 8; i++) pool[sit].flower[i] = p->flower[i];
    pool[sit].door_wind = p->door;
    pool[sit].first_round = p->first_round;

    if (sigsetjmp(jb, 1)) {
      printf("%s HANG\n", p->id);
      continue;
    }
    alarm(2);
    make = check_make(sit, p->win, 1);
    alarm(0);
    if (!make) {
      printf("%s NOTWIN\n", p->id);
      continue;
    }
    max_index = 0;
    max_sum = card_comb[0].tai_sum;
    for (i = 0; i < comb_num; i++)
      if (card_comb[i].tai_sum > max_sum) { max_index = i; max_sum = card_comb[i].tai_sum; }
    printf("%s WIN combos=%d total=%d", p->id, comb_num, card_comb[max_index].tai_sum);
    for (i = 0; i <= 52; i++)
      if (card_comb[max_index].tai_score[i])
        printf(" %d:%d", i, card_comb[max_index].tai_score[i]);
    printf("\n");
  }
  return 0;
}
