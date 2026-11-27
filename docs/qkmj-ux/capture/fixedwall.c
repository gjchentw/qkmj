/*
 * fixedwall.so：用 LD_PRELOAD 讓原版用戶端依指定的順序發牌，遊戲邏輯完全不變。
 *
 * 原版每一局只在兩個地方用到亂數（都透過 drand48）：
 *   1. open_deal()     取 0–3 決定哪一家的門風是東
 *   2. generate_card() 把 144 張牌依固定順序逐張放進牌牆的隨機空位
 * 這個函式庫攔下 drand48()，依 QKMJ_WALL 檔案的內容回傳對應的數值，
 * 讓牌牆剛好等於檔案指定的順序。檔案每列是一局：
 *   <開門 0–3> <第 0 張的牌碼> ... <第 143 張的牌碼>
 * 牌碼與原版相同：1–9 萬、11–19 索、21–29 筒、31–34 東南西北、
 * 41 紅中、42 白板、43 青發、51–58 春夏秋冬梅蘭菊竹。
 * 檔案的列用完之後回到真正的 drand48()。
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define TILES 144
#define MAX_HANDS 32

/* 與 qkmjclient/card.c 的 all_card 相同 */
static const int all_card[TILES] = {
  1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,6,6,6,6,
  7,7,7,7,8,8,8,8,9,9,9,9,11,11,11,11,12,12,12,12,
  13,13,13,13,14,14,14,14,15,15,15,15,16,16,16,16,
  17,17,17,17,18,18,18,18,19,19,19,19,21,21,21,21,
  22,22,22,22,23,23,23,23,24,24,24,24,25,25,25,25,
  26,26,26,26,27,27,27,27,28,28,28,28,29,29,29,29,
  31,31,31,31,32,32,32,32,33,33,33,33,34,34,34,34,
  41,41,41,41,42,42,42,42,43,43,43,43,51,52,53,54,
  55,56,57,58
};

static int walls[MAX_HANDS][TILES];
static int doors[MAX_HANDS];
static int hands = -1;   /* 檔案裡有幾局；-1 表示還沒讀 */
static int hand = 0;     /* 目前第幾局 */
static int step = 0;     /* 這一局第幾次呼叫：0 是開門，1–144 是洗牌 */
static char filled[TILES];

static void load(void)
{
  const char *path = getenv("QKMJ_WALL");
  FILE *fp;

  hands = 0;
  if (path == NULL || (fp = fopen(path, "r")) == NULL)
    return;
  while (hands < MAX_HANDS && fscanf(fp, "%d", &doors[hands]) == 1) {
    int i;
    for (i = 0; i < TILES; i++)
      if (fscanf(fp, "%d", &walls[hands][i]) != 1)
        break;
    if (i < TILES)
      break;
    hands++;
  }
  fclose(fp);
}

double drand48(void)
{
  static double (*real)(void);
  int i, j, tile, target = -1, index = 0;

  if (hands < 0)
    load();
  if (hand >= hands) {
    if (real == NULL)
      real = (double (*)(void)) dlsym(RTLD_NEXT, "drand48");
    return real();
  }
  if (step == 0) {
    memset(filled, 0, sizeof filled);
    step = 1;
    return (doors[hand] + 0.5) / 4.0;
  }
  i = step - 1;
  tile = all_card[i];
  for (j = 0; j < TILES; j++)
    if (!filled[j] && walls[hand][j] == tile) {
      target = j;
      break;
    }
  if (target < 0) {            /* 檔案內容不是一副完整的牌 */
    for (j = 0; j < TILES; j++)
      if (!filled[j]) {
        target = j;
        break;
      }
  }
  for (j = 0; j < target; j++)
    if (!filled[j])
      index++;
  filled[target] = 1;
  if (++step > TILES) {
    step = 0;
    hand++;
  }
  /* generate_card() 取 (int)(剩餘空位數 * 回傳值) 當作第幾個空位 */
  return (index + 0.5) / (double) (TILES - i);
}
