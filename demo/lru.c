#include "kernel/types.h"
#include "user/user.h"
int main(void) {
  int mask = democtl(2), ok = 1;
  int ids[] = {1,3,5,6,7,9};
  char *names[] = {"two misses, one allocation", "bucket migration",
      "oldest idle victim", "timestamp on final release",
      "waiter protects buffer", "all pinned: skip read-ahead"};
  printf("[lru] V5 | CPU=%d | kernel self-tests recorded at boot\n", DEMO_CPUS);
  for (int i=0; i<6; i++) {
    int id=ids[i];
    if (id==1 && DEMO_CPUS==1) {
      printf("K01 SKIP: requires two harts\n");
      continue;
    }
    int pass = mask >= 0 && (mask & (1 << id));
    printf("K0%d %s: %s\n", id, pass?"PASS":"FAIL", names[i]);
    if (!pass) ok=0;
  }
  int state=democtl(8);
  if (state<0) {
    printf("LIVE: %s\n",state==-2?"cache busy, retry":"invalid cache mapping or victim");
    exit(1);
  }
  printf("LIVE: mapped=%d idle=%d next_slot=%d (-1 if full)\n",
         state>>16,(state>>8)&255,(state&255)-1);
  printf("LIVE PASS: unique mappings and LRU candidate match full scan\n");
  exit(!ok);
}
