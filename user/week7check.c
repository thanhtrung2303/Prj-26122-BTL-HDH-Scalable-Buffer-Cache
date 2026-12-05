#include "kernel/types.h"
#include "kernel/fcntl.h"
#include "kernel/cache_stats.h"
#include "user/user.h"

int testresources(int counts[2]);

static void
check(int ok, const char *message)
{
  if (!ok) {
    printf("FAIL: %s\n", message);
    exit(1);
  }
}

static void
stats(void)
{
  struct cache_stats before, after, zero = {0};
  check(cachestat((struct cache_stats *)-1) == -1, "bad cachestat pointer");
  check(cachestat(&before) == 0, "valid cachestat after rejection");
  printf("PASS cachestat invalid pointer\n");

  // Shell is waiting. Generate demand activity before resetting, then
  // snapshot in the same process with no file or console I/O in between.
  int fd = open("README", O_RDONLY);
  char byte;
  check(fd >= 0 && read(fd, &byte, 1) == 1 && close(fd) == 0, "fixture read");
  check(cachestat(&before) == 0 && before.demand_lookups > 0,
        "pre-reset activity");
  check(cachereset() == 0 && cachestat(&after) == 0, "reset and snapshot");
  check(memcmp(&after, &zero, sizeof(after)) == 0,
        "nonzero counter after reset");
  printf("PASS cachereset all nine counters zero\n");
}

static void
resources(void)
{
  int before[2], after[2], status = -1;
  char data[512] = {0};
  check(sync() == 0 && testresources(before) == 0, "initial snapshot");
  int pid = fork();
  check(pid >= 0, "fork");
  if (pid == 0) {
    int fd = open("w7leak.tmp", O_CREATE | O_RDWR);
    check(fd >= 0, "create");
    for (int i = 0; i < 32; i++)
      check(write(fd, data, sizeof(data)) == sizeof(data), "write");
    check(close(fd) == 0, "close");
    exit(0);
  }
  check(wait(&status) == pid && status == 0, "wait for writer");
  check(unlink("w7leak.tmp") == 0, "unlink");
  check(sync() == 0 && testresources(after) == 0, "final snapshot");
  printf("free_pages before=%d after=%d delta=%d\n", before[0], after[0],
         after[0] - before[0]);
  printf("free_inodes before=%d after=%d delta=%d\n", before[1], after[1],
         after[1] - before[1]);
  check(before[0] > 0 && before[1] > 0 && before[0] == after[0] &&
          before[1] == after[1],
        "resource counts changed");
  printf("PASS resources\n");
}

int
main(void)
{
  stats();
  resources();
  exit(0);
}
