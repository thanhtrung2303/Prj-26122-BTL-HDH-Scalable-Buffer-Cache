// Hash-bucket buffer cache.
// Reserve one slot, release its lock, then buckets ascending -> lru_clock_lock.
// Release cache spinlocks before waiting for a sleeplock or disk I/O.

#include "types.h"
#include "param.h"
#include "spinlock.h"
#include "sleeplock.h"
#include "riscv.h"
#include "defs.h"
#include "fs.h"
#include "buf.h"
#include "cache_stats.h"

#define NB_BUCKET 97

struct cache_bucket {
  struct spinlock lock;
  struct buf *head;
} __attribute__((aligned(64)));

static struct {
  struct spinlock slot[NBUF];
  struct cache_bucket bucket[NB_BUCKET];
  struct buf buf[NBUF];
} bcache;

// Each entry is protected by the corresponding bucket lock.
static struct cache_stats bucket_stats[NB_BUCKET];

static struct spinlock lru_clock_lock;
static uint64 lru_clock;

// An idle timestamp is a hint, never permission to reuse a buffer.
// Only the slot lock holder may set reserved. Only its owner clears it.
// A reservation serializes remaps, but does not block hits or pinning.
// Bucket locks serialize hits, publication and reference counts.
#define UNUSED_SLOT (~(uint64)0)
static uint64 idle_since[NBUF];
static uint reserved[NBUF];

static void
take_reference(struct buf *b)
{
  if (b->refcnt == 0)
    __atomic_store_n(&idle_since[b - bcache.buf], 0, __ATOMIC_RELEASE);
  b->refcnt++;
}

static uint
cache_hash(uint dev, uint blockno)
{
  return ((uint64)blockno + (uint64)dev) % NB_BUCKET;
}

// Caller holds the corresponding bucket lock.
static struct buf *
lookup(uint index, uint dev, uint blockno)
{
  struct buf *b;

  for (b = bcache.bucket[index].head; b; b = b->hnext) {
    if (b->mapped && b->dev == dev && b->blockno == blockno)
      return b;
  }
  return 0;
}

static void
lock_all_buckets(void)
{
  for (int i = 0; i < NB_BUCKET; i++)
    acquire(&bcache.bucket[i].lock);
}

static void
unlock_all_buckets(void)
{
  for (int i = NB_BUCKET - 1; i >= 0; i--)
    release(&bcache.bucket[i].lock);
}

// out points to kernel memory. Copy to user space only after this returns.
// Counters describe recorded events; a lookup may still be waiting for I/O.
void
bcache_stats_snapshot(struct cache_stats *out)
{
  struct cache_stats total = {0};

  lock_all_buckets();
  for (int i = 0; i < NB_BUCKET; i++) {
    const struct cache_stats *s = &bucket_stats[i];

    total.demand_lookups += s->demand_lookups;
    total.demand_lookup_hits += s->demand_lookup_hits;
    total.demand_lookup_misses += s->demand_lookup_misses;
    total.demand_disk_reads += s->demand_disk_reads;
    total.read_ahead_lookups += s->read_ahead_lookups;
    total.read_ahead_lookup_hits += s->read_ahead_lookup_hits;
    total.read_ahead_lookup_misses += s->read_ahead_lookup_misses;
    total.read_ahead_skips += s->read_ahead_skips;
    total.read_ahead_disk_reads += s->read_ahead_disk_reads;
  }
  unlock_all_buckets();

  *out = total;
}

// Reset counters only, preserving cached data and replacement state.
// An in-flight request may record its lookup before reset and its I/O after.
void
bcache_stats_reset(void)
{
  lock_all_buckets();
  memset(bucket_stats, 0, sizeof(bucket_stats));
  unlock_all_buckets();
}

// Caller holds all bucket locks. Used only to verify apparent exhaustion.
// Prefer unmapped buffers, then the oldest idle buffer.
// Equal timestamps retain the lowest array index.
static struct buf *
choose_victim(void)
{
  struct buf *victim = 0;

  for (int i = 0; i < NBUF; i++) {
    struct buf *b = &bcache.buf[i];

    if (b->refcnt != 0)
      continue;

    if (!b->mapped)
      return b;

    if (victim == 0 || b->lastuse < victim->lastuse)
      victim = b;
  }
  return victim;
}

// Scan without a global lock. Skip busy slots, prefer unused slots and
// break timestamp ties by array order. Retry if another CPU wins the race.
static int
oldest_slot(uint64 *stamp)
{
  int slot = -1;
  *stamp = 0;
  for (int i = 0; i < NBUF; i++) {
    uint64 hint = __atomic_load_n(&idle_since[i], __ATOMIC_RELAXED);
    if (hint && (slot < 0 || hint < *stamp || hint == UNUSED_SLOT)) {
      if (__atomic_load_n(&reserved[i], __ATOMIC_RELAXED))
        continue;
      slot = i;
      *stamp = hint;
      if (hint == UNUSED_SLOT)
        break;
    }
  }
  return slot;
}

static void
unlock_pair(uint src, uint dst, int slot)
{
  if (src > dst)
    release(&bcache.bucket[src].lock);
  release(&bcache.bucket[dst].lock);
  if (src < dst)
    release(&bcache.bucket[src].lock);
  // Publish mapping changes to the next successful reservation.
  __atomic_store_n(&reserved[slot], 0, __ATOMIC_RELEASE);
  pop_off();
}

// Caller holds the old bucket lock.
static void
unlink_buffer(struct buf *b)
{
  uint index = cache_hash(b->dev, b->blockno);
  struct buf **link = &bcache.bucket[index].head;

  while (*link && *link != b)
    link = &(*link)->hnext;

  if (*link == 0)
    panic("bcache: missing buffer");

  *link = b->hnext;
  b->hnext = 0;
}

// Caller holds the buffer's bucket lock.
static void
drop_reference(struct buf *b)
{
  if (b->refcnt == 0)
    panic("bcache: refcnt underflow");

  b->refcnt--;

  if (b->refcnt == 0) {
    acquire(&lru_clock_lock);

    // Send error if lru_clock reaches max value.
    if (lru_clock == UNUSED_SLOT - 1) {
      panic("bcache: lru clock overflow");
    }

    b->lastuse = ++lru_clock;
    __atomic_store_n(&idle_since[b - bcache.buf], b->lastuse, __ATOMIC_RELEASE);
    release(&lru_clock_lock);
  }
}

void
binit(void)
{
  initlock(&lru_clock_lock, "bcache.clock");
  lru_clock = 0;
  memset(bucket_stats, 0, sizeof(bucket_stats));

  for (int i = 0; i < NB_BUCKET; i++) {
    initlock(&bcache.bucket[i].lock, "bcache.bucket");
    bcache.bucket[i].head = 0;
  }

  for (int i = 0; i < NBUF; i++) {
    struct buf *b = &bcache.buf[i];

    b->valid = 0;
    b->disk = 0;
    b->dev = 0;
    b->blockno = 0;
    b->refcnt = 0;
    b->mapped = 0;
    b->hnext = 0;
    b->lastuse = 0;
    idle_since[i] = UNUSED_SLOT;
    initlock(&bcache.slot[i], "bcache.eviction");
    initsleeplock(&b->lock, "buffer");
  }
}

#if BCACHE_K01 && !BCACHE_SELFTEST
#error "BCACHE_K01 requires BCACHE_SELFTEST"
#endif

#if BCACHE_K01
#define K01_BLOCK (FSSIZE + 300)
static int k01_arrivals, k01_allocations, k01_rechecks;
static struct buf *k01_child_buf;

// Both harts must miss before either can enter the eviction path.
// Stay on this hart until its peer arrives. No cache lock is held.
static void
k01_after_miss(void)
{
  push_off();
  uint64 start = r_time();
  __atomic_add_fetch(&k01_arrivals, 1, __ATOMIC_ACQ_REL);
  while (__atomic_load_n(&k01_arrivals, __ATOMIC_ACQUIRE) != 2) {
    if (r_time() - start > 50000000)
      panic("K01: second hart did not reach miss");
  }
  pop_off();
}
#endif

// Caller holds the target bucket lock.
static void
record_lookup_hit(struct cache_stats *stats, enum cache_source source)
{
  if (source == DEMAND) {
    stats->demand_lookups++;
    stats->demand_lookup_hits++;
  } else {
    stats->read_ahead_lookups++;
    stats->read_ahead_lookup_hits++;
  }
}

// Success: returns a referenced buffer without taking its sleeplock.
// READ_AHEAD may return 0 when no buffer is available.
static struct buf *
bget_ref(uint dev, uint blockno, enum cache_source source)
{
  uint index = cache_hash(dev, blockno);
  struct cache_stats *stats = &bucket_stats[index];
  struct buf *b;

  // Fast path: lock only the target bucket.
  acquire(&bcache.bucket[index].lock);
  b = lookup(index, dev, blockno);

  if (b) {
    take_reference(b);
    record_lookup_hit(stats, source);
    release(&bcache.bucket[index].lock);
    return b;
  }

  release(&bcache.bucket[index].lock);

#if BCACHE_K01
  if (dev == ROOTDEV && blockno == K01_BLOCK)
    k01_after_miss();
#endif

  for (;;) {
    uint64 stamp;
    int slot = oldest_slot(&stamp);
    uint src = index;
    if (slot < 0) {
      // Only a consistent snapshot can establish true exhaustion.
      lock_all_buckets();
    } else {
      // Keep this hart runnable until the reservation is returned. Never
      // hold the eviction lock while waiting for either bucket.
      push_off();
      acquire(&bcache.slot[slot]);
      if (__atomic_load_n(&reserved[slot], __ATOMIC_ACQUIRE) ||
          __atomic_load_n(&idle_since[slot], __ATOMIC_RELAXED) != stamp) {
        release(&bcache.slot[slot]);
        pop_off();
        continue;
      }
      __atomic_store_n(&reserved[slot], 1, __ATOMIC_RELAXED);
      release(&bcache.slot[slot]);
      // Other installers skip this slot. Hits can still change refcnt
      // and lastuse, so both remain subject to the locked checks below.
      struct buf *v = &bcache.buf[slot];
      if (v->mapped)
        src = cache_hash(v->dev, v->blockno);
      if (src < index)
        acquire(&bcache.bucket[src].lock);
      acquire(&bcache.bucket[index].lock);
      if (src > index)
        acquire(&bcache.bucket[src].lock);
    }

    // Every installer holds the destination bucket through publication.
    b = lookup(index, dev, blockno);
    if (b) {
#if BCACHE_K01
      if (dev == ROOTDEV && blockno == K01_BLOCK)
        k01_rechecks++;
#endif
      take_reference(b);
      record_lookup_hit(stats, source);
      if (slot < 0)
        unlock_all_buckets();
      else
        unlock_pair(src, index, slot);
      return b;
    }

    if (slot < 0) {
      if (choose_victim()) {
        unlock_all_buckets();
        continue;
      }
      if (source == READ_AHEAD) {
        stats->read_ahead_lookups++;
        stats->read_ahead_skips++;
      }
      unlock_all_buckets();
      if (source == READ_AHEAD)
        return 0;
      panic("bget: no buffers");
    }

    b = &bcache.buf[slot];
    if (b->refcnt || (b->mapped && b->lastuse != stamp)) {
      unlock_pair(src, index, slot);
      continue;
    }
    // Invalidate the old hint before publishing the busy replacement.
    __atomic_store_n(&idle_since[slot], 0, __ATOMIC_RELEASE);
    if (b->mapped)
      unlink_buffer(b);

#if BCACHE_K01
    if (dev == ROOTDEV && blockno == K01_BLOCK)
      k01_allocations++;
#endif
    b->dev = dev;
    b->blockno = blockno;
    b->mapped = 1;
    b->valid = 0;
    b->refcnt = 1;
    b->lastuse = 0;

    b->hnext = bcache.bucket[index].head;
    bcache.bucket[index].head = b;
    if (source == DEMAND) {
      stats->demand_lookups++;
      stats->demand_lookup_misses++;
    } else {
      stats->read_ahead_lookups++;
      stats->read_ahead_lookup_misses++;
    }
    unlock_pair(src, index, slot);
    return b;
  }
}

static struct buf *
bget_source(uint dev, uint blockno, enum cache_source source)
{
  struct buf *b = bget_ref(dev, blockno, source);
  if (b)
    acquiresleep(&b->lock);
  return b;
}

// Count device requests. One paired read transfers two blocks.
static void
count_read(struct buf *b, enum cache_source source)
{
  uint index = cache_hash(b->dev, b->blockno);
  acquire(&bcache.bucket[index].lock);
  if (source == DEMAND)
    bucket_stats[index].demand_disk_reads++;
  else
    bucket_stats[index].read_ahead_disk_reads++;
  release(&bcache.bucket[index].lock);
}

static struct buf *
bread_source(uint dev, uint blockno, enum cache_source source)
{
  struct buf *b = bget_source(dev, blockno, source);

  if (b == 0)
    return 0;

  if (!b->valid) {
    count_read(b, source);
    virtio_disk_rw(b, 0);
    b->valid = 1;
  }

  return b;
}

struct buf *
bread(uint dev, uint blockno)
{
  return bread_source(dev, blockno, DEMAND);
}

struct buf *
bread_ra(uint dev, uint blockno)
{
  return bread_source(dev, blockno, READ_AHEAD);
}

// Both physical addresses were checked by the inode layer. Never wait
// for a second sleeplock while holding the first. Return completed prefix.
int
prefetch_pair(uint dev, uint first)
{
  struct buf *a = bget_source(dev, first, READ_AHEAD);
  if (!a)
    return 0;
  struct buf *b = bget_ref(dev, first + 1, READ_AHEAD);
  if (b && !tryacquiresleep(&b->lock)) {
    // The other user owns the contents. Drop only our temporary reference.
    uint index = cache_hash(dev, first + 1);
    acquire(&bcache.bucket[index].lock);
    drop_reference(b);
    release(&bcache.bucket[index].lock);
    b = 0;
  }
  if (!a->valid) {
    count_read(a, READ_AHEAD);
    if (b && !b->valid) {
      virtio_disk_read_pair(a, b);
      b->valid = 1;
#if READ_AHEAD_TRACE
      printk("READ_AHEAD_PAIR first=%d second=%d\n", first, first + 1);
#endif
    } else {
      virtio_disk_rw(a, 0);
    }
    a->valid = 1;
  } else if (b && !b->valid) {
    count_read(b, READ_AHEAD);
    virtio_disk_rw(b, 0);
    b->valid = 1;
  }
  // Release in stream order to preserve recency.
  brelse(a);
  if (b)
    brelse(b);
  return b ? 2 : 1;
}

void
bwrite(struct buf *b)
{
  if (!holdingsleep(&b->lock))
    panic("bwrite");

  virtio_disk_rw(b, 1);
}

void
brelse(struct buf *b)
{
  if (!holdingsleep(&b->lock))
    panic("brelse");

  releasesleep(&b->lock);

  // Our reference keeps the mapping stable until decremented.
  uint index = cache_hash(b->dev, b->blockno);

  acquire(&bcache.bucket[index].lock);
  drop_reference(b);
  release(&bcache.bucket[index].lock);
}

void
bpin(struct buf *b)
{
  // Caller already owns a valid reference.
  uint index = cache_hash(b->dev, b->blockno);

  acquire(&bcache.bucket[index].lock);

  if (b->refcnt == 0)
    panic("bpin: no reference");

  b->refcnt++;
  release(&bcache.bucket[index].lock);
}

void
bunpin(struct buf *b)
{
  // The existing pin keeps the mapping stable.
  uint index = cache_hash(b->dev, b->blockno);

  acquire(&bcache.bucket[index].lock);
  drop_reference(b);
  release(&bcache.bucket[index].lock);
}
#if BCACHE_SELFTEST

extern struct superblock sb;

void
bcache_test_s02(void)
{
  struct cache_stats actual;
  struct cache_stats expected = {0};
  struct buf *b;

  // Use an on-disk block from the freshly built filesystem image.
  uint blockno = sb.size - 1;
  uint index = cache_hash(ROOTDEV, blockno);

  acquire(&bcache.bucket[index].lock);
  int cached = lookup(index, ROOTDEV, blockno) != 0;
  release(&bcache.bucket[index].lock);
  if (cached)
    panic("S02: expected a cold block");

  bcache_stats_reset();

  b = bread_ra(ROOTDEV, blockno);
  if (b == 0)
    panic("S02: bread_ra returned 0");
  brelse(b);

  expected.read_ahead_lookups = 1;
  expected.read_ahead_lookup_misses = 1;
  expected.read_ahead_disk_reads = 1;

  bcache_stats_snapshot(&actual);
  if (memcmp(&actual, &expected, sizeof(actual)) != 0)
    panic("S02: wrong counters after bread_ra");

  b = bread(ROOTDEV, blockno);
  brelse(b);

  expected.demand_lookups = 1;
  expected.demand_lookup_hits = 1;

  bcache_stats_snapshot(&actual);
  if (memcmp(&actual, &expected, sizeof(actual)) != 0)
    panic("S02: wrong counters after bread");

  printk("PASS S02: read-ahead lookup=1 miss=1 disk_reads=1\n");
  printk("PASS S02: demand lookup=1 hit=1 disk_reads=0\n");

  bcache_stats_reset();
}

// Called before fsinit, with every buffer pinned and no concurrent cache user.
static void
check_stats(void)
{
  struct cache_stats snapshot, again;
  const struct cache_stats zero = {0};
  uint64 clock_before = lru_clock;

  // Distinct fields in every bucket catch omitted fields/buckets and narrowing.
  lock_all_buckets();
  for (int i = 0; i < NB_BUCKET; i++) {
    uint64 n = i + 1;
    bucket_stats[i] = (struct cache_stats){
      .demand_lookups = 3 * n,
      .demand_lookup_hits = n,
      .demand_lookup_misses = 2 * n,
      .demand_disk_reads = (1ULL << 32) + 4 * n,
      .read_ahead_lookups = 18 * n,
      .read_ahead_lookup_hits = 5 * n,
      .read_ahead_lookup_misses = 6 * n,
      .read_ahead_skips = 7 * n,
      .read_ahead_disk_reads = 8 * n,
    };
  }
  unlock_all_buckets();

  uint64 sum = NB_BUCKET * (NB_BUCKET + 1) / 2;
  const struct cache_stats expected = {
    3 * sum,  sum,     2 * sum, ((uint64)NB_BUCKET << 32) + 4 * sum,
    18 * sum, 5 * sum, 6 * sum, 7 * sum,
    8 * sum,
  };
  bcache_stats_snapshot(&snapshot);
  bcache_stats_snapshot(&again);
  if (memcmp(&snapshot, &expected, sizeof(snapshot)) != 0 ||
      memcmp(&snapshot, &again, sizeof(snapshot)) != 0)
    panic("stats: snapshot aggregation");

  bcache_stats_reset();
  bcache_stats_snapshot(&snapshot);
  if (memcmp(&snapshot, &zero, sizeof(snapshot)) != 0)
    panic("stats: reset counters");
  bcache_stats_reset();
  bcache_stats_snapshot(&again);
  if (memcmp(&again, &zero, sizeof(again)) != 0)
    panic("stats: repeated reset");

  if (lru_clock != clock_before)
    panic("stats: reset clock");
  for (int i = 0; i < NBUF; i++) {
    struct buf *b = &bcache.buf[i];
    // Fixture references went 1 -> 2 -> 1, so lastuse must still be zero.
    if (!b->mapped || b->valid || b->refcnt != 1 || b->lastuse != 0)
      panic("stats: reset cache state");
  }
  printk("PASS: stats snapshot aggregation and counter-only reset\n");
}

// Check both representations while mappings are stable. A repeated pointer
// also catches a cycle before following the same link a second time.
static void
check_mappings(void)
{
  int seen[NBUF] = {0};

  lock_all_buckets();
  for (uint i = 0; i < NB_BUCKET; i++) {
    for (struct buf *b = bcache.bucket[i].head; b; b = b->hnext) {
      int j = 0;
      while (j < NBUF && b != &bcache.buf[j])
        j++;
      if (j == NBUF || seen[j] || !b->mapped ||
          cache_hash(b->dev, b->blockno) != i)
        panic("bcache: invalid bucket chain");
      seen[j] = 1;
    }
  }
  for (int j = 0; j < NBUF; j++) {
    struct buf *b = &bcache.buf[j];
    // These self-tests run after all installers have finished.
    if (__atomic_load_n(&reserved[j], __ATOMIC_ACQUIRE))
      panic("bcache: leaked reservation");
    if (seen[j] != b->mapped)
      panic("bcache: lost mapping");
    for (int k = 0; k < j && b->mapped; k++) {
      struct buf *other = &bcache.buf[k];
      if (other->mapped && other->dev == b->dev && other->blockno == b->blockno)
        panic("bcache: duplicate key");
    }
  }
  unlock_all_buckets();
}

#if BCACHE_K01
void
bcache_k01_child(void)
{
  k01_child_buf = bget_source(ROOTDEV, K01_BLOCK, DEMAND);
  brelse(k01_child_buf);
  kexit(0);
}

void
bcache_k01(void)
{
  int pid = kfork();
  if (pid < 0)
    panic("K01: fork");
  struct buf *b = bget_source(ROOTDEV, K01_BLOCK, DEMAND);
  brelse(b);
  if (kwait(0) != pid || k01_arrivals != 2 || k01_allocations != 1 ||
      k01_rechecks != 1 || b != k01_child_buf || b->refcnt != 0)
    panic("K01: miss/recheck mismatch");
  check_mappings();
  printk("PASS K01: two hart misses, one allocation, one recheck hit\n");
}
#endif

// Run once, before fsinit, while no other process uses the cache.
// Synthetic mappings are tested without issuing disk I/O.
void
bcache_selftest(void)
{
  struct buf *held[NBUF];
  struct buf *b;
  uint base = FSSIZE + 100;

  printk("BCACHE SELFTEST starting\n");

  // Fill the entire cache with pinned buffers.
  for (int i = 0; i < NBUF; i++) {
    held[i] = bget_source(ROOTDEV, base + i, DEMAND);
    bpin(held[i]);
    brelse(held[i]);
  }

  // A hit must reuse the existing mapping, even with no idle buffer.
  check_stats();
  for (int i = 0; i < NBUF; i++) {
    b = bget_source(ROOTDEV, base + i, DEMAND);

    if (b != held[i])
      panic("selftest: duplicate mapping");

    brelse(b);
  }
  printk("PASS: pinned mappings and repeated lookup\n");

  // This block is absent. All buffers are pinned.
  // bread_ra must return before any disk I/O can occur.
  if (bread_ra(ROOTDEV, base + NBUF) != 0)
    panic("selftest: full cache");

  printk("PASS: read-ahead returns zero when full\n");

  // Free exactly one buffer. The next miss must reuse that buffer.
  // Changing dev by one also changes its hash bucket.
  bunpin(held[0]);

  b = bget_source(ROOTDEV + 1, base, DEMAND);
  if (b != held[0])
    panic("selftest: wrong victim");

  if (b->dev != ROOTDEV + 1 || b->blockno != base)
    panic("selftest: wrong mapping");

  // Pin the new mapping, so the entire cache is pinned again.
  bpin(b);
  brelse(b);

  // The old mapping must no longer exist.
  if (bget_source(ROOTDEV, base, READ_AHEAD) != 0)
    panic("selftest: stale mapping");

  // The new mapping must be found at its new bucket.
  b = bget_source(ROOTDEV + 1, base, DEMAND);
  if (b != held[0])
    panic("selftest: moved lookup");
  brelse(b);

  // Every other pinned mapping must remain intact.
  for (int i = 1; i < NBUF; i++) {
    b = bget_source(ROOTDEV, base + i, DEMAND);
    if (b != held[i])
      panic("selftest: pinned victim");
    brelse(b);
  }

  printk("PASS: unpin, reuse and bucket migration\n");
  check_mappings();

  // Recycle the sole idle buffer again, this time within its current bucket.
  bunpin(held[0]);
  b = bget_source(ROOTDEV + 1, base + NB_BUCKET, DEMAND);
  if (b != held[0])
    panic("K03: wrong same-bucket victim");
  bpin(b);
  brelse(b);
  if (bget_source(ROOTDEV + 1, base, READ_AHEAD) != 0)
    panic("K03: stale same-bucket key");
  check_mappings();
  printk("PASS K03: same/cross-bucket reuse and mapping invariants\n");

  for (int i = 0; i < NBUF; i++)
    bunpin(held[i]);

  // Remove synthetic mappings before normal filesystem startup.

  // K05: Hold all buffers, then release two from different buckets.
  for (int i = 0; i < NBUF; i++)
    held[i] = bget_source(ROOTDEV, base + i, DEMAND);

  // Make the buffer in the higher-numbered bucket the older one.
  int older = 0;
  int newer = 1;

  if (cache_hash(ROOTDEV, base) < cache_hash(ROOTDEV, base + 1)) {
    older = 1;
    newer = 0;
  }

  brelse(held[older]);
  brelse(held[newer]);

  // A cache miss should reuse the buffer that was released first.
  b = bget_source(ROOTDEV, base + NBUF, DEMAND);

  if (b != held[older])
    panic("selftest: global LRU");

  held[older] = b;
  printk("PASS K05: oldest idle buffer across buckets\n");

  // K06: Reacquire the remaining idle buffer and test pin/unpin.
  b = bget_source(ROOTDEV, base + newer, DEMAND);

  uint64 previous = b->lastuse;
  uint64 clock_before = lru_clock;

  bpin(b);
  brelse(b);

  // refcnt from 2 to 1: timestamp remain unchanged.
  if (b->refcnt != 1 || b->lastuse != previous || lru_clock != clock_before)
    panic("selftest: timestamp while pinned");

  // All buffers are now either held or pinned.
  if (bget_source(ROOTDEV, base + NBUF + 1, READ_AHEAD) != 0)
    panic("selftest: reused pinned buffer");

  bunpin(b);

  // refcnt from 1 to 0: assign new timestamp.
  if (b->refcnt != 0 || b->lastuse != clock_before + 1 ||
      lru_clock != clock_before + 1)
    panic("selftest: last unpin timestamp");

  printk("PASS K06: timestamp only on final release\n");

  // Release the remaining held buffers; the newer buffer is now idle.
  for (int i = 0; i < NBUF; i++) {
    if (i != newer)
      brelse(held[i]);
  }
  lock_all_buckets();

  for (int i = 0; i < NBUF; i++) {
    b = &bcache.buf[i];

    if (b->refcnt != 0)
      panic("selftest: leaked reference");

    b->mapped = 0;
    b->valid = 0;
    b->dev = 0;
    b->blockno = 0;
    b->lastuse = 0;
    idle_since[i] = UNUSED_SLOT;
    b->hnext = 0;
  }

  for (int i = 0; i < NB_BUCKET; i++)
    bcache.bucket[i].head = 0;

  acquire(&lru_clock_lock);
  lru_clock = 0;
  release(&lru_clock_lock);

  unlock_all_buckets();

  printk("BCACHE SELFTEST PASSED\n");
}

#define K07_BLOCK (FSSIZE + 200)

static int k07_can_release;

void
bcache_k07_child(void)
{
  struct buf *b = bget_source(ROOTDEV, K07_BLOCK, DEMAND);
  uint index = cache_hash(ROOTDEV, K07_BLOCK);

  // Hold the final reference until the parent checks the first release.
  while (!__atomic_load_n(&k07_can_release, __ATOMIC_ACQUIRE))
    yield();

  acquire(&bcache.bucket[index].lock);
  uint64 previous = b->lastuse;
  release(&bcache.bucket[index].lock);

  brelse(b);

  acquire(&bcache.bucket[index].lock);
  if (b->refcnt != 0 || b->lastuse <= previous)
    panic("K07: final release did not update timestamp");
  release(&bcache.bucket[index].lock);

  kexit(0);
}

void
bcache_k07(void)
{
  struct buf *held[NBUF];
  uint index = cache_hash(ROOTDEV, K07_BLOCK);

  // Fill the cache with synthetic buffers without reading from disk.
  for (int i = 0; i < NBUF; i++)
    held[i] = bget_source(ROOTDEV, K07_BLOCK + i, DEMAND);

  struct buf *b = held[0];
  uint64 previous = b->lastuse;
  int pid = kfork();
  if (pid < 0)
    panic("K07: fork failed");

  acquire(&tickslock);
  uint start = ticks;
  release(&tickslock);

  // Wait until the child sleeps on this exact buffer lock.
  while (!bcache_k07_sleeping(pid, &b->lock)) {
    acquire(&tickslock);
    uint elapsed = ticks - start;
    release(&tickslock);

    if (elapsed >= 100)
      panic("K07: child did not sleep on buffer");
    yield();
  }

  acquire(&bcache.bucket[index].lock);
  if (b->refcnt != 2)
    panic("K07: waiter reference missing");
  release(&bcache.bucket[index].lock);

  brelse(b);

  acquire(&bcache.bucket[index].lock);
  if (b->refcnt != 1 || b->lastuse != previous)
    panic("K07: timestamp changed before final release");
  release(&bcache.bucket[index].lock);

  // All buffers still have references, so a cache miss must return zero.
  if (bget_source(ROOTDEV, K07_BLOCK + NBUF, READ_AHEAD) != 0)
    panic("K07: reused referenced buffer");

  for (int i = 1; i < NBUF; i++)
    brelse(held[i]);

  __atomic_store_n(&k07_can_release, 1, __ATOMIC_RELEASE);
  if (kwait(0) != pid)
    panic("K07: wait failed");

  printk("PASS K07: waiter protects buffer until final release\n");
}
#endif
