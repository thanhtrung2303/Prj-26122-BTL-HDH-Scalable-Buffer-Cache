#include "kernel/types.h"
#include "kernel/fcntl.h"
#include "kernel/cache_stats.h"
#include "user/user.h"

static uchar data[512];
static uint64 requests[2];
static int elapsed[2];

static void
fail(char *why)
{
  fprintf(2,"RA FAIL: %s\n",why);
  exit(1);
}

static void
create_input(void)
{
  int fd = open("radata", O_WRONLY | O_CREATE | O_TRUNC);
  if (fd<0) fail("create input");
  for (int b=0; b<192; b++) {
    for (int i=0; i<512; i++) data[i]=(uchar)(b+i);
    if (write(fd,data,512)!=512) fail("write");
  }
  if (close(fd)<0) fail("close");
}

static void
scan(int verify)
{
  int fd=open("radata", O_RDONLY);
  if (fd<0) fail("open");
  for (int b=0; b<192; b++) {
    if (read(fd,data,512)!=512) fail("short read");
    if (verify)
      for (int i=0; i<512; i++)
        if (data[i]!=(uchar)(b+i)) fail("corrupt byte");
  }
  if (read(fd,data,1)!=0 || close(fd)<0) fail("EOF/close");
}

static void
measure(int on)
{
  struct cache_stats s;
  if (democtl(on)!=0) fail("mode");
  scan(1); // Same untimed byte check and warmup for each mode.
  if (democtl(on)!=0 || cachereset()<0) fail("reset");
  int start=uptime();
  for (int pass=0; pass<200; pass++) scan(0);
  elapsed[on]=uptime()-start;
  if (cachestat(&s)<0) fail("snapshot");
  uint64 pairs=democtl(4), triggers=democtl(5);
  requests[on]=s.demand_disk_reads+s.read_ahead_disk_reads;
  printf("RA %s | ticks=%d requests=%lu lookups_ra=%lu\n",
         on?"ON":"OFF",elapsed[on],requests[on],s.read_ahead_lookups);
  printf("  triggers=%lu paired_IO=%lu bytes=19660800\n",triggers,pairs);
  if (on && (!triggers || !s.read_ahead_lookups)) fail("no read-ahead");
  if (!on && (pairs || triggers || s.read_ahead_lookups)) fail("RA active in OFF");
  if (on && !pairs) printf("WARN: no paired I/O observed\n");
}

int main(void)
{
  printf("[ra] V5 | CPU=%d | 96 KiB x 200 passes per mode\n",DEMO_CPUS);
  create_input();
  measure(0);
  measure(1);
  printf("OFF minus ON: ticks=%d requests=%d\n",elapsed[0]-elapsed[1],
         (int)requests[0]-(int)requests[1]);
  printf("PASS: byte checks, EOF, read sizes and RA modes\n");
  exit(0);
}
