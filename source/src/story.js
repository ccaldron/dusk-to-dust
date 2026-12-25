// The radio play. l = distance along the route; every beat fires once.
export function buildStory(route) {
  const K = route.K; const B = (l, ids, o = {}) => ({ l, ids: Array.isArray(ids) ? ids : [ids], ...o });
  return [
    B(K[2] - 38, 'b10'), B(K[3] + 60, 'b06'), B(K[4] + 40, 'b14', { look: 'back' }), B(K[5] + 40, 'b12'), B(K[8] + 30, 'b13'),
    B(K[12] + 12, 'b15', { point: 'left', brake: true }), B(K[15] - 12, 'b16', { look: 'right' }), B(K[16] - 42, 'b17', { point: 'ahead' }), B(K[19] - 6, 'b18', { lamp: true }), B(K[21] + 34, 'b19'),
    B(K[21] - 27 + (K[25] - K[21] + 27.6) * .47 - 3, 'b20', { look: 'left', prio: 1 }), B(K[21] - 27 + (K[25] - K[21] + 27.6) * .47 + 14, 'b20b', { look: 'me' }), B(K[21] - 27 + (K[25] - K[21] + 27.6) * .66 - 15, 'b21', { look: 'up' }),
    B(K[25] + 34, ['h10', 'b22'], { night: true }), B(K[27] - 6, 'b23'), B(K[31] - 18, ['h12', 'b25'], { meteors: true }), B(K[33] + 10, 'b28', { point: 'ahead' }), B(K[34] + 6, 'b28b'), B(K[35] + 10, 'b29')
  ].sort((a, b) => a.l - b.l);
}
export const CHECKPOINTS = route => { const K = route.K; return [
  { id: 'start', name: 'The lander', l: 20, gap: 262 }, { id: 'field', name: 'Boulder field', l: K[8] - 10, gap: 240 }, { id: 'rim', name: 'Canyon rim', l: K[12] - 30, gap: 230 }, { id: 'tube', name: 'Lava tube', l: K[20] - 6, gap: 150 }, { id: 'night', name: 'Behind the night', l: K[25] + 22, gap: -135 }, { id: 'last', name: 'The last mile', l: K[31] - 40, gap: 210 }, { id: 'hot', name: 'Mission 1: Hot Rock', l: route.len - 9, gap: 90, mis: 'hot' }, { id: 'robot', name: 'Mission 2: The Quiet Robot', l: route.len - 9, gap: 90, mis: 'robot' }, { id: 'quake', name: 'Mission 3: Moonquake', l: route.len - 9, gap: 90, mis: 'quake' }, { id: 'hop', name: 'Liftoff: Three Miles West', l: route.len - 9, gap: 90, mis: 'hop' }, { id: 'fly', name: 'Up to the ship', l: route.len - 8, gap: 120 }, { id: 'float', name: 'The Long Float', l: route.len - 8, gap: 120, chap: true }, { id: 'home', name: 'Splashdown', l: route.len - 8, gap: 120, chap: true }, { id: 'sea', name: 'On the water', l: route.len - 8, gap: 120, chap: true }]; };
export function rank(s) {
  if (s.fails === 0 && s.margin > 150) return ['OUTRAN THE NIGHT', 'The sun would like a word about your speed.'];
  if (s.fails === 0) return ['STEELY-EYED', 'Close enough to feel the cold. Nobody has to know.'];
  if (s.fails < 3) return ['STILL COUNTS', 'Any launch you can climb out of is a good one.'];
  return ['BARELY REGISTERED', 'Houston has asked that you never drive again.'];
}
