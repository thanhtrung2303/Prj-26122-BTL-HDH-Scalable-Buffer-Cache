// Sleeping locks

#include "types.h"
#include "riscv.h"
#include "defs.h"
#include "param.h"
#include "memlayout.h"
#include "spinlock.h"
#include "proc.h"
#include "sleeplock.h"

void
initsleeplock(struct sleeplock *lk, char *name)
{
  initlock(&lk->lk, "sleep lock");
  lk->name = name;
  lk->waiters = 0;
  lk->locked = 0;
  lk->pid = 0;
}

void
acquiresleep(struct sleeplock *lk)
{
  acquire(&lk->lk);
  while (lk->locked) {
    // Count the entire interval from registration through reacquisition.
    // A release between sleep_prepare and sleep still clears the channel.
    lk->waiters++;
    sleep_prepare(lk);
    release(&lk->lk);
    sleep();
    acquire(&lk->lk);
    lk->waiters--;
  }
  lk->locked = 1;
  lk->pid = myproc()->pid;
  release(&lk->lk);
}

int
tryacquiresleep(struct sleeplock *lk)
{
  acquire(&lk->lk);
  int ok = !lk->locked;
  if (ok) {
    lk->locked = 1;
    lk->pid = myproc()->pid;
  }
  release(&lk->lk);
  return ok;
}

void
releasesleep(struct sleeplock *lk)
{
  acquire(&lk->lk);
  lk->locked = 0;
  lk->pid = 0;
  if (lk->waiters)
    wakeup(lk);
  release(&lk->lk);
}

int
holdingsleep(struct sleeplock *lk)
{
  int r;

  acquire(&lk->lk);
  r = lk->locked && (lk->pid == myproc()->pid);
  release(&lk->lk);
  return r;
}
