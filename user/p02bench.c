#include "kernel/types.h"
#include "kernel/fcntl.h"
#include "kernel/cache_stats.h"
#include "user/user.h"

#define BLOCK_SIZE 512
#define NUM_BLOCKS 192

static char buf[BLOCK_SIZE];

static int
setup(void)
{
  int fd;

  fd = open("p02data", O_CREATE | O_WRONLY);
  if (fd < 0) {
    fprintf(2, "p02bench: cannot create p02data\n");
    return -1;
  }

  // Create a 192-block file: 192 * 512 = 96 KiB.
  for (int i = 0; i < NUM_BLOCKS; i++) {
    for (int j = 0; j < BLOCK_SIZE; j++)
      buf[j] = (char)(i + j);

    if (write(fd, buf, BLOCK_SIZE) != BLOCK_SIZE) {
      fprintf(2, "p02bench: write failed\n");
      close(fd);
      return -1;
    }
  }

  close(fd);
  printf("p02bench: created p02data, size=%d bytes\n",
         NUM_BLOCKS * BLOCK_SIZE);
  return 0;
}

static int
run(void)
{
  int fd;
  int n;
  int total = 0;
  int pass;
  int pass_bytes;
  int start, end;
  struct cache_stats stats;

  #define P02_PASSES 200

  if (cachereset() < 0) {
    fprintf(2, "p02bench: counter reset failed\n");
    return -1;
  }

  start = uptime();

  for (pass = 0; pass < P02_PASSES; pass++) {
    pass_bytes = 0;

    fd = open("p02data", O_RDONLY);
    if (fd < 0) {
      fprintf(2, "p02bench: cannot open p02data\n");
      return -1;
    }

    while ((n = read(fd, buf, sizeof(buf))) > 0) {
      pass_bytes += n;
      total += n;
    }

    close(fd);

    if (n < 0) {
      fprintf(2, "p02bench: read failed\n");
      return -1;
    }

    if (pass_bytes != NUM_BLOCKS * BLOCK_SIZE) {
      fprintf(2, "p02bench: incomplete file read\n");
      return -1;
    }
  }

  end = uptime();

  if (cachestat(&stats) < 0) {
    fprintf(2, "p02bench: counter snapshot failed\n");
    return -1;
  }

  printf("P02_RESULT\n");
  printf("passes: %d\n", P02_PASSES);
  printf("bytes_read: %d\n", total);
  printf("elapsed_ticks: %d\n", end - start);

  printf("demand_lookups: %lu\n", stats.demand_lookups);
  printf("demand_lookup_hits: %lu\n", stats.demand_lookup_hits);
  printf("demand_lookup_misses: %lu\n", stats.demand_lookup_misses);
  printf("demand_disk_reads: %lu\n", stats.demand_disk_reads);

  printf("read_ahead_lookups: %lu\n", stats.read_ahead_lookups);
  printf("read_ahead_lookup_hits: %lu\n",
         stats.read_ahead_lookup_hits);
  printf("read_ahead_lookup_misses: %lu\n",
         stats.read_ahead_lookup_misses);
  printf("read_ahead_skips: %lu\n", stats.read_ahead_skips);
  printf("read_ahead_disk_reads: %lu\n", stats.read_ahead_disk_reads);

  printf("total_disk_reads: %lu\n",
         stats.demand_disk_reads + stats.read_ahead_disk_reads);

  return 0;
}

int
main(int argc, char *argv[])
{
  if (argc == 2 && strcmp(argv[1], "setup") == 0) {
    if (setup() < 0)
      exit(1);
    exit(0);
  }

  if (argc == 2 && strcmp(argv[1], "run") == 0) {
  run();
  exit(0);
  }

  fprintf(2, "Usage: p02bench setup | run\n");
  exit(1);
}