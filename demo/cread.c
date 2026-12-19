#include "kernel/types.h"
#include "user/user.h"
int main(void) {
  printf("[cread] D03 | V5 | CPU=%d | 3 readers | shared then separate files\n", DEMO_CPUS);
  char *args[] = {"d03test", 0};
  exec("d03test",args);
  fprintf(2,"FAIL: cannot start d03test\n");
  exit(1);
}
