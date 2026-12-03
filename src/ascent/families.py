"""Additional procedurally generated environment families (ASCENT brief, families B, D, E, F, G).

Every family keeps the GridWorld *interface*: a 55-float egocentric observation (wall 5x5, resource 5x5, one-hot last
action, pickup bit) and 4 actions. The *semantics* differ, and each class states how. Policies trained on the default
world are evaluated zero-shot, so these are transfer tests, not in-distribution results.

* B  `narrow`     restricted field of view: the outer ring of the 5x5 view reads as free/empty (only 3x3 is real).
* D  `survival`   energy budget + hazards. Energy starts at 22, costs 1 per step, +10 per resource; reaching 0 fails.
                  Hazards are rendered in the wall channel (they look like walls); stepping onto one fails at once.
                  Moving into a real wall is blocked, as in the default world.
* E  `explore`    one distant resource (BFS distance >= 10) on a 15x15 map, 120 steps. Also reports coverage.
* F  `keydoor`    ordered objectives: only the current target is visible/collectable. Target 1 is a key; the final
                  goal sits in a pocket closed by a door cell, rendered as a wall until the key is collected.
* G  `continuous` continuous 2-D point mass on the same wall grid: actions are accelerations, velocity is damped and
                  clipped, collisions stop motion on the blocked axis; the 5x5 view is sampled at the rounded position;
                  a resource is collected within 0.5 of its cell centre. A separate experiment by the brief's rule:
                  the action semantics (force, not displacement) differ from the grid world.
"""
from __future__ import annotations

import numpy as np

from .env import ACTIONS, GridWorld, bfs_dist


class NarrowView(GridWorld):
    def clean_map(self):
        o = super().clean_map()
        o[:, 0, :] = o[:, -1, :] = o[:, :, 0] = o[:, :, -1] = 0.0
        return o


class Survival(GridWorld):
    E0, E_STEP, E_RES, N_HAZ = 22, 1, 10, 6

    def __init__(self, seed, **kw):
        kw.setdefault("max_steps", 80)
        super().__init__(seed, **kw)
        rng = np.random.default_rng([int(seed), 31337])
        self.hazards = set()
        for _ in range(200):
            free = [tuple(int(v) for v in c) for c in np.argwhere(~self.walls)
                    if tuple(c) != self.pos and tuple(c) not in self.res]
            pick = {free[i] for i in rng.choice(len(free), self.N_HAZ, replace=False)}
            w = self.walls.copy()
            for c in pick:
                w[c] = True
            reach = bfs_dist(w, self.pos)
            if all(reach[r] >= 0 for r in self.res):
                self.hazards = pick
                break
        self.energy, self.dead = self.E0, False

    def clean_map(self):
        real = self.walls
        w = real.copy()
        for c in self.hazards:
            w[c] = True
        self.walls = w
        try:
            return super().clean_map()
        finally:
            self.walls = real

    def step(self, a):
        if self.done:
            return True
        dy, dx = ACTIONS[a]
        n = (self.pos[0] + dy, self.pos[1] + dx)
        before = self.collected
        super().step(a)
        if n in self.hazards:
            self.dead = True
        self.energy += self.E_RES * (self.collected - before) - self.E_STEP
        if self.energy <= 0 and not self.success:
            self.dead = True
        return self.done

    @property
    def success(self):
        return len(self.res) == 0 and not self.dead

    @property
    def done(self):
        return self.dead or len(self.res) == 0 or self.t >= self.max_steps


class Explore(GridWorld):
    MIN_DIST = 10

    def __init__(self, seed, **kw):
        kw.update({"size": 15, "n_res": 1, "max_steps": 120})
        super().__init__(seed, **kw)
        d = bfs_dist(self.walls, self.pos)
        far = [tuple(int(v) for v in c) for c in np.argwhere(d >= self.MIN_DIST)]
        if not far:
            far = [tuple(int(v) for v in np.unravel_index(int(d.argmax()), d.shape))]
        r = far[int(np.random.default_rng([int(seed), 271]).integers(len(far)))]
        self.res = {r}
        self.res0 = frozenset(self.res)
        self.reachable = int((d >= 0).sum())
        self.visited = {self.pos}

    def step(self, a):
        out = super().step(a)
        self.visited.add(self.pos)
        return out

    @property
    def coverage(self):
        return len(self.visited) / max(1, self.reachable)


class KeyDoor(GridWorld):
    """Targets in order: key, then intermediate resource(s), then the goal in a door-closed pocket."""

    def __init__(self, seed, **kw):
        kw.setdefault("n_res", 3)
        kw.setdefault("max_steps", 90)
        super().__init__(seed, **kw)
        rng = np.random.default_rng([int(seed), 4242])
        s = self.size
        order = sorted(self.res, key=lambda c: rng.random())
        for _ in range(300):
            g = (int(rng.integers(2, s - 2)), int(rng.integers(2, s - 2)))
            if g == self.pos or g in order[:-1]:
                continue
            nb = [(g[0] + dy, g[1] + dx) for dy, dx in ACTIONS]
            door = nb[int(rng.integers(4))]
            w = self.walls.copy()
            w[g] = False
            for c in nb:
                w[c] = True
            if self.pos in nb or any(r in nb for r in order[:-1]):
                continue
            reach_closed = bfs_dist(w, self.pos)
            if not all(reach_closed[r] >= 0 for r in order[:-1]):
                continue
            w2 = w.copy()
            w2[door] = False
            if bfs_dist(w2, self.pos)[g] < 0:
                continue
            self.walls, self.door, self.goal = w, door, g
            order = order[:-1] + [g]
            break
        else:
            self.door, self.goal = None, order[-1]
        self.order = order
        self.res = {order[0]}
        self.res0 = frozenset(order)
        self.k = 0

    def step(self, a):
        before = self.collected
        out = super().step(a)
        if self.collected > before:
            if self.k == 0 and self.door is not None:
                self.walls[self.door] = False
            self.k += 1
            if self.k < len(self.order):
                self.res = {self.order[self.k]}
        return self.done

    @property
    def success(self):
        return self.k >= len(self.order)

    @property
    def done(self):
        return self.success or self.t >= self.max_steps


class Continuous(GridWorld):
    ACC, DAMP, VMAX, R_COLLECT = 0.45, 0.55, 1.0, 0.5

    def __init__(self, seed, **kw):
        kw.setdefault("max_steps", 90)
        super().__init__(seed, **kw)
        self.p = np.array(self.pos, float)
        self.v = np.zeros(2)

    def step(self, a):
        self.v = np.clip(self.DAMP * self.v + self.ACC * ACTIONS[a], -self.VMAX, self.VMAX)
        for ax in (0, 1):
            q = self.p.copy()
            q[ax] += self.v[ax]
            if self.walls[int(round(q[0])), int(round(q[1]))]:
                self.v[ax] = 0.0
            else:
                self.p = q
        self.pos = (int(round(self.p[0])), int(round(self.p[1])))
        self.got = 0.0
        for r in list(self.res):
            if np.hypot(self.p[0] - r[0], self.p[1] - r[1]) <= self.R_COLLECT:
                self.res.discard(r)
                self.got = 1.0
                self.collected += 1
        self.t += 1
        self.last_a = a
        return self.done


FAMILIES = {
    "narrow": (NarrowView, {}, "B"),
    "survival": (Survival, {}, "D"),
    "explore": (Explore, {}, "E"),
    "keydoor": (KeyDoor, {}, "F"),
    "continuous": (Continuous, {}, "G"),
}
