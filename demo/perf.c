#include "kernel/types.h"
#include "kernel/fs.h"
#include "kernel/fcntl.h"
#include "kernel/w6locks.h"
#include "user/user.h"
#include "w6input.h"

_Static_assert(BSIZE == W6_BSIZE, "fixture and filesystem block sizes differ");
_Static_assert(W6_READERS <= 10, "fixture names use a one-digit reader ID");
int w6locks(struct w6counts *);

static uchar expected[W6_BLOCKS][BSIZE];
static uchar actual[BSIZE];

static int
readfile(char *name, int pass)
{
  int fd = open(name, O_RDONLY);
  if (fd < 0) {
    fprintf(2, "W6 FAIL open %s pass=%d\n", name, pass);
    return -1;
  }
  for (int b = 0; b < W6_BLOCKS; b++) {
    int n = read(fd, actual, BSIZE);
    if (n != BSIZE) {
      fprintf(2, "W6 FAIL %s pass=%d block=%d bytes=%d\n", name, pass, b, n);
      close(fd);
      return -1;
    }
    if (memcmp(actual, expected[b], BSIZE) != 0) {
      int i = 0;
      while (i < BSIZE && actual[i] == expected[b][i])
        i++;
      fprintf(2, "W6 FAIL %s pass=%d block=%d byte=%d\n", name, pass, b, i);
      close(fd);
      return -1;
    }
  }
  int eof = read(fd, actual, 1);
  int closed = close(fd);
  if (eof != 0 || closed < 0) {
    fprintf(2, "W6 FAIL EOF/close %s pass=%d\n", name, pass);
    return -1;
  }
  return 0;
}

static void
reader(int id, int ready, int gate)
{
  char name[] = "w6data0";
  char start;
  name[6] = '0' + id;
  for (int b = 0; b < W6_BLOCKS; b++)
    for (int i = 0; i < BSIZE; i++)
      expected[b][i] = (37 * id + 19 * b + 17 * i + 13 * (i >> 8)) % 251;

  if (write(ready, "r", 1) != 1)
    exit(1);
  close(ready);
  if (read(gate, &start, 1) != 1 || start != 'g')
    exit(1);
  close(gate);

  for (int pass = 0; pass < W6_PASSES; pass++)
    if (readfile(name, pass) < 0)
      exit(1);
  exit(0);
}

int
phase(int count)
{
  int ready[2], gate[2], children = 0;
  char tokens[W6_READERS];
  struct w6counts before[W6_NGROUP], after[W6_NGROUP];
  if (democtl(count ? 7 : 6) != 0) exit(1);
  if (pipe(ready) < 0 || pipe(gate) < 0) {
    fprintf(2, "W6 FAIL pipe\n");
    exit(1);
  }
  for (; children < W6_READERS; children++) {
    int pid = fork();
    if (pid < 0)
      break;
    if (pid == 0) {
      close(ready[0]);
      close(gate[1]);
      reader(children, ready[1], gate[0]);
    }
  }
  close(ready[1]);
  close(gate[0]);
  int ok = children == W6_READERS;
  for (int i = 0; ok && i < children; i++)
    ok = read(ready[0], &tokens[i], 1) == 1 && tokens[i] == 'r';
  close(ready[0]);
  if (ok && count)
    ok = w6locks(before) == 0;
  uint64 start = democtl(3);
  if (ok) {
    memset(tokens, 'g', sizeof(tokens));
    ok = write(gate[1], tokens, sizeof(tokens)) == sizeof(tokens);
  }
  close(gate[1]); // An early error also wakes children blocked at the gate.
  for (int i = 0; i < children; i++) {
    int status = -1;
    if (wait(&status) < 0 || status != 0)
      ok = 0;
  }
  if (!ok) {
    fprintf(2, "W6 FAIL reader/barrier/wait\n");
    exit(1);
  }
  uint64 elapsed = democtl(3) - start;
  if (!elapsed) exit(1);
  if (!count) {
    // QEMU virt timebase = 10 MHz. Report hundredths of MiB/s.
    uint64 speed = 4000000000UL / elapsed;
    printf("P01: 4 MiB in %lu ms, %lu.%d%d MiB/s (guest timer)\n",
           elapsed/10000, speed/100, (int)(speed/10%10), (int)(speed%10));
  }
  uint64 total=0;
  if (count) {
    const char *names[] = {"global", "bucket", "eviction", "lru_clock"};
    if (w6locks(after) != 0) {
      fprintf(2, "W6 FAIL post-read snapshot\n");
      exit(1);
    }
    for (int i = 0; i < W6_NGROUP; i++) {
      total += after[i].failed - before[i].failed;
      printf("W6 LOCK %s acquires=%lu failed=%lu\n", names[i],
             after[i].acquires - before[i].acquires,
             after[i].failed - before[i].failed);
    }
  }
  if (count) {
    if (after[W6_BUCKET].acquires == before[W6_BUCKET].acquires) exit(1);
    printf("P04: total_failed=%lu\n", total);
  }
  printf("DATA PASS bytes=%d\n", W6_READERS * W6_BLOCKS * BSIZE * W6_PASSES);
  return 0;
}

int main(void)
{
  printf("[perf] V5 | CPU=%d | RA OFF | 4 readers x 16 KiB x 64\n", DEMO_CPUS);
  if (democtl(0) != 0) exit(1);
  for (int i=0; i<2; i++) {
    printf("P01 %s\n",i ? "repeat":"first");
    phase(0);
  }
  for (int i=0; i<2; i++) {
    printf("P04 %s\n",i ? "repeat":"first");
    phase(1);
  }
  int fd = open(DEMO_CPUS==1 ? "ref1" : "ref4", O_RDONLY);
  if (fd>=0) {
    char buf[256];
    int n;
    while ((n=read(fd,buf,sizeof(buf)))>0)
      write(1,buf,n);
    close(fd);
  }
  exit(0);
}
