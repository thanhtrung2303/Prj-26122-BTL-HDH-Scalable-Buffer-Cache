// Built only into the common P01/P04 test disk. See scripts/quang_week06.py.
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
main(int argc, char **argv)
{
  int ready[2], gate[2], children = 0;
  char tokens[W6_READERS], go[3];
  struct w6counts before[W6_NGROUP], after[W6_NGROUP];
  if (argc != 2 || (strcmp(argv[1], "P01") && strcmp(argv[1], "P04"))) {
    fprintf(2, "W6 FAIL usage: w6bench P01|P04\n");
    exit(1);
  }
  int count = strcmp(argv[1], "P04") == 0;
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
  if (ok) {
    // Host starts its monotonic clock immediately before sending "go\n".
    write(1, "W6 READY\n", 9);
    ok = read(0, go, sizeof(go)) == sizeof(go) && memcmp(go, "go\n", 3) == 0;
  }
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
  write(1, "W6 END\n", 7);
  if (count) {
    const char *names[] = {"global", "bucket", "eviction", "lru_clock"};
    if (w6locks(after) != 0) {
      fprintf(2, "W6 FAIL post-read snapshot\n");
      exit(1);
    }
    for (int i = 0; i < W6_NGROUP; i++)
      printf("W6 LOCK %s acquires=%lu failed=%lu\n", names[i],
             after[i].acquires - before[i].acquires,
             after[i].failed - before[i].failed);
  }
  printf("W6 PASS bytes=%d\n", W6_READERS * W6_BLOCKS * BSIZE * W6_PASSES);
  exit(0);
}
