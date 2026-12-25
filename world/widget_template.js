// 定点観測 CAM __CAM__ (__ROOM__). 201号室の住人の暮らしは現実の時計だけで決まる。6台とも同じ日を計算するので、同じ世界が映る。
// 映像は Blender で撮った画像で、GitHub に置いてある。毎晩その日の分だけ撮った写真（days）があればそれを、無ければ撮り置き（v6）を映す。
const CAM = "__CAM__", ME = "__ME__", TITLE = { c1: "ROOM", c2: "KITCHEN", c3: "BALCONY", c4: "ENTRANCE", c5: "HALLWAY", c6: "BATH" }["__ME__"];
const ASSETS = "https://raw.githubusercontent.com/6hp5zyqx9j-afk/gf-maze/teiten-assets/v6/";
const DAYS = "https://raw.githubusercontent.com/6hp5zyqx9j-afk/teiten-/days/";
const FRAMES = new Set(__FRAMES__);
// 和室は壁のカレンダーが月ごとに変わる。1月7日までは棚に鏡餅
const seaFor = day => { if (ME !== "c1") return ""; const d = new Date(day * DAY), m = d.getUTCMonth() + 1; return m === 12 ? "12/" : m === 1 ? (d.getUTCDate() <= 7 ? "1n/" : "1/") : "2/"; };
const DAY = 86400000, FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const dayAt = (y, m, d) => Date.UTC(y, m - 1, d) / DAY;
const FORMATS = new Map(), formatOf = (locale, o) => { const k = locale + JSON.stringify(o); if (!FORMATS.has(k)) FORMATS.set(k, new Intl.DateTimeFormat(locale, o)); return FORMATS.get(k); };
const clockOf = (now, zone) => { const p = {}; for (const { type, value } of formatOf("en-US", { timeZone: zone, year: "numeric", month: "numeric", day: "numeric", hour: "numeric", minute: "numeric", second: "numeric", hourCycle: "h23" }).formatToParts(new Date(now))) p[type] = +value;
  return { day: dayAt(p.year, p.month, p.day), min: p.hour * 60 + p.minute, sec: p.second, y: p.year, mo: p.month, d: p.day }; };
const weekdayOf = day => new Date(day * DAY).getUTCDay();   // 0 = Sunday
const hash = n => { n = (n ^ 61) ^ (n >>> 16); n = Math.imul(n, 9); n ^= n >>> 4; n = Math.imul(n, 0x27d4eb2d); n ^= n >>> 15; return (n >>> 0) / 4294967296; };
const rng = seed => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const H = (h, m = 0) => h * 60 + m;
const DOY = day => day - dayAt(new Date(day * DAY).getUTCFullYear(), 1, 1);
const sun = day => { const c = Math.cos(2 * Math.PI * (DOY(day) - 172) / 365); return { rise: Math.round((5.55 - 1.2 * c) * 60), set: Math.round((17.75 + 1.2 * c) * 60) }; };   // 東京、季節で変わる

// ---- 住人の一日: [開始分, 場所 c1..c5 | "out", 行動]
// 週ごとの出来事。第0週は 2026-12-21 の月曜。最初の住人の分は筋書きどおり、次の住人からは前の週の続きとして決まる
const WEEK0 = Math.floor((dayAt(2026, 12, 21) + 3) / 7), NEWLIFE = dayAt(2026, 12, 26);
const SCRIPT = "night plain plain job wait cold plain job wait bill night night job wait work work work work plain plain work cold wait plain bill bill night night plain night bill plain plain cold plain night night plain plain job wait plain last last".split(" ");
const NEXT = { job: ["wait"], wait: ["work", "bill", "job", "plain"], work: ["work", "work", "work", "cold", "plain"], bill: ["night", "bill", "job"], night: ["night", "plain", "cold"], cold: ["plain", "bill", "wait"], plain: ["job", "bill", "night", "plain", "cold"] };
const WEEKS = SCRIPT.slice(), LONG = 46;
const weekOf = w => { while (WEEKS.length <= w) { const n = WEEKS.length, k = (n - 44) % LONG, l = NEXT[WEEKS[n - 1]]; WEEKS.push(k >= LONG - 2 ? "last" : k < 1 ? "plain" : l[Math.floor(hash(n * 7 + 11) * l.length)]); } return WEEKS[w] || "plain"; };
const lifeOf = day => { const w = Math.floor((day + 3) / 7) - WEEK0, first = w < 44, k = first ? w : (w - 44) % LONG, len = first ? 44 : LONG; return { w, k, len, end: k === len - 1 }; };
// 住人がいなくなる週: 火曜の明け方に出ていき、木曜まで無人。金曜に次の住人が来る
const STORY = day => { const { w, end } = lifeOf(day), wd = weekdayOf(day); if (end && wd >= 2 && wd <= 4) return "gone"; if (end && wd !== 1) return "plain"; const mon = new Date((Math.floor((day + 3) / 7) * 7 - 3) * DAY), md = (mon.getUTCMonth() + 1) * 100 + mon.getUTCDate(), st = weekOf(w); return st !== "last" && (md >= 1226 || md <= 103) ? "plain" : st; };
const arrives = day => lifeOf(day).end && weekdayOf(day) === 5, quiet = day => day < NEWLIFE || ["night", "work", "last", "gone"].includes(STORY(day)) || lifeOf(day).end || (STORY(day) === "cold" && weekdayOf(day) >= 2 && weekdayOf(day) <= 4);
// 12日に一度だけの、めずらしい日
const RARES = ["visit", "locked", "outage", "vigil", "longbath", "overnight"];
const RAREDAYS = new Map(), rareDay = b => { if (!RAREDAYS.has(b)) { const o = Math.floor(hash(b * 41 + 3) * 11); RAREDAYS.set(b, [...Array(12).keys()].map(i => b * 12 + ((o + i) % 12)).find(d => !quiet(d)) ?? -1); } return RAREDAYS.get(b); };
const RARE = day => { const b = Math.floor(day / 12); return quiet(day) || rareDay(b) !== day ? "" : RARES[(b * 5 + Math.floor(hash(Math.floor(b / 6) * 9 + 1) * 6)) % 6]; };
// その日の過ごし方と、17日ごとに変わるお気に入り
const KIND = day => { if (quiet(day) || RARE(day)) return ""; const r = hash(day * 53 + 7); return r < 0.07 ? "lazy" : r < 0.13 ? "sleepless" : r < 0.21 ? "clean" : r < 0.27 ? "away" : r < 0.32 ? "still" : ""; };
const BOOMS = ["window", "squat", "laundry", "ceiling", "walk", "curl", "sit", "corner", "phone", "roll", "rail", "tea"];
const BOOM = day => (day < NEWLIFE ? "" : BOOMS[(Math.floor(day / 17) * 5) % 12]);
// 隣の明かり。ついている夜は、ベランダに出ることが少し増える。季節に一度、9日ほど留守にする
const nextAway = day => { const b = Math.floor(day / 97), s = b * 97 + 20 + Math.floor(hash(b * 7 + 3) * 60); return day >= NEWLIFE && day >= s && day < s + 9; };
const nextLit = day => !nextAway(day) && hash(day * 23 + 5) < 0.6;
const APPLE = day => { const b = Math.floor(day / 38); return day >= NEWLIFE && b * 38 + Math.floor(hash(b * 17 + 5) * 38) === day && nextLit(day); };   // 隣の人が帰ってくるところが映る夜
const PASS = new Set([20931,21412,21602,22022,22447,22546]);
const nightOut = day => (STORY(day) === "night" && weekdayOf(day) >= 1 && weekdayOf(day) <= 5 ? "vest" : RARE(day) === "overnight" ? "muf" : "");
const bedOf = day => nightOut(day) ? H(30) : KIND(day) === "sleepless" ? H(27, 30) + Math.floor(hash(day * 3 + 1) * 100) : H(22, 30) + Math.floor(rng(day * 977 + 13)() * 180);
const wakeOf = day => nightOut(day - 1) ? H(14) + Math.floor(rng(day * 31)() * 90) : STORY(day) === "work" && weekdayOf(day) >= 1 && weekdayOf(day) <= 5 ? H(6) + Math.floor(rng(day * 733 + 7)() * 50) : KIND(day) === "lazy" || KIND(day - 1) === "sleepless" ? H(11) + Math.floor(rng(day * 733 + 7)() * 200) : H(6) + Math.floor(rng(day * 733 + 7)() * 270);
const ACTS = [[26, "c1", "tv"], [18, "c1", "tea"], [12, "c1", "phone"], [7, "c1", "window"], [3, "c1", "corner"], [6, "c1", "curl"], [6, "c1", "roll"], [3, "c1", "ceiling"], [8, "c2", "sink"], [4, "c2", "fridge"], [2, "c2", "squat"], [7, "c3", "rail"], [4, "c3", "sit"], [2, "c3", "tea"], [2, "c3", "phone"], [3, "c3", "laundry"], [2, "c5", "walk"], [2, "c4", "home"]];
// 長居すると不自然な行動の、最長の分数。ベランダは 20 分まで
const CAP = { home: 5, fridge: 5, squat: 10, laundry: 15, sink: 15, window: 25, corner: 40, ceiling: 40 }, capOf = (p, a) => Math.min(CAP[a] ?? 999, p === "c3" ? 20 : 999);
const VAR = { tv: 3, tea: 3, phone: 3, window: 2, corner: 2, curl: 2, drink: 3, sleep: 2, cook: 2, sink: 2, fridge: 2, rail: 2, sit: 2, home: 2, leave: 2, write: 2, call: 2, bath: 2 };
// 行動名は "home2-tie" のように、基本 + 番号 + 身につけた物（muf マフラー / tie ネクタイ / vest 反射ベスト）
const baseOf = act => act.replace(/\d*(-.*)?$/, ""), plainOf = act => act.replace(/\d+/, ""), vary = (act, i) => (i ? act.replace(/^[a-z]+/, x => x + (i + 1)) : act);
const SUBST = { call: "phone", read: "phone", suit: "stare", trash: "fridge", laundry: "rail", tea: "sit", box: "home", bag: "fridge", sit: "rail", boxopen: "tea" };   // その明るさで撮っていない場面の代わり
const pick = (R, list) => { let v = R() * list.reduce((a, x) => a + x[0], 0); for (const x of list) if ((v -= x[0]) < 0) return x; return list[list.length - 1]; };
const PLANS = new Map();
const plan = day => {
  if (PLANS.has(day)) return PLANS.get(day);
  if (STORY(day) === "gone") { const p = weekdayOf(day) === 2 ? [[0, "c1", "sleep"], [H(4, 38), "c1", "window"], [H(4, 47), "c4", "leave-muf"], [H(4, 55), "c5", "go-muf"], [H(4, 58), "out", ""]] : [[0, "out", ""]]; PLANS.set(day, p); return p; }
  const kind = KIND(day), rare = RARE(day), boom = BOOM(day), acts = kind || boom ? ACTS.map(([w, p, a]) => [w * (a === boom ? (w < 5 ? 6 : 2.5) : 1) * (kind === "still" ? (["corner", "ceiling", "window"].includes(a) ? 7 : 0.3) : 1), p, a]) : ACTS;
  const near = day < NEWLIFE ? 0.15 : nextLit(day) ? 0.4 : nextAway(day) ? 0.3 : 0.08;
  const R = rng(day * 101 + 1), wd = weekdayOf(day), story = STORY(day), s = sun(day), segs = [], between = (a, b) => a + Math.floor(R() * (b - a));
  const prev = bedOf(day - 1), wake = wakeOf(day), bed = bedOf(day), sick = story === "cold" && wd >= 2 && wd <= 4;
  let t = 0;
  if (prev > 1440) {   // 夜勤明け、または夜更かし
    const kit = nightOut(day - 1);
    if (kit) segs.push([0, "out", ""], [prev - 1440 - 14, "c5", "walk-" + kit], [prev - 1440 - 10, "c5", "door-" + kit], [prev - 1440 - 7, "c4", "home-" + kit]);
    else segs.push([0, "c1", R() < 0.5 ? "tv" : "tea"]);
    t = prev - 1440;
  }
  segs.push([t, "c1", sick ? "sick" : "sleep"]);
  if (R() < 0.22) { const w = between(H(2), H(4, 30)); if (w > t + 30 && w < wake - 30) { const at = R() < 0.7 ? ["c2", "fridge"] : ["c4", "stand"]; R(); segs.push([w, ...at], [w + between(4, 14), "c1", sick ? "sick" : "sleep"]); } }   // 夜中にふらっと
  const beats = [], beat = (from, to, b) => beats.push({ from: between(from, to), ...b });
  if (story === "job") {
    if (wd === 1) beat(H(9), H(14), { place: "c1", act: "read", len: between(60, 180) });
    if (wd === 2) beat(H(11), H(15), { out: true, len: between(90, 200), after: ["c2", "bag", 12] });
    if (wd === 3) { beat(H(9), H(12), { place: "c1", act: "write", len: between(60, 150) }); beat(H(14), H(18), { place: "c1", act: "write", len: between(40, 120) }); }
    if (wd === 4) beat(H(7, 30), H(8, 30), { out: true, suit: true, dress: true, len: between(420, 600) });
    if (wd === 5) beat(H(9), H(11), { place: "c1", act: "call", len: between(240, 420) });
    if (wd === 6) beat(H(10), H(14), { place: "c2", act: "trash", len: between(15, 35) });
    if (wd === 0) beat(H(11), H(13), { place: "c1", act: "drink", len: between(360, 600) });
  } else if (story === "wait") {
    if (wd === 1 || wd === 3) beat(H(12), H(16), { place: "c1", act: "phone", len: between(150, 300) });
    if (wd === 2) beat(H(19), H(21), { place: "c1", act: "drink", len: between(120, 200) });
    if (wd === 4) beat(H(20), H(22), { place: "c1", act: "corner", len: between(60, 120) });
    if (wd === 5) beat(H(10), H(12), { out: true, len: between(240, 480) });
    if (wd === 6) beat(H(13), H(16), { place: "c3", act: "phone", len: between(40, 90) });
  } else if (story === "bill") {
    if (wd === 1) beat(H(17), H(20), { place: "c4", act: "paper", len: between(6, 18) });
    if (wd === 2) beat(H(20), H(22), { place: "c1", act: "curl", len: between(90, 180) });
    if (wd === 3) beat(H(13), H(16), { place: "c1", act: "phone", len: between(30, 90) });
    if (wd === 4) beat(H(10), H(12), { out: true, len: between(120, 240) });
  } else if (story === "cold") {
    if (wd === 1) beat(H(19), H(21), { place: "c1", act: "curl", len: between(60, 120) });
  }
  else if (story === "work") {   // 勤め人。金曜は飲んで帰る。最後の週の金曜は昼に帰される
    if (wd >= 1 && wd <= 5) beat(H(7), H(7, 40), { out: true, suit: true, dress: true, len: wd === 5 && STORY(day + 7) !== "work" ? between(200, 260) : wd === 5 ? between(800, 860) : between(600, 720), after: R() < 0.5 ? ["c2", "bag", 8] : null });
    if (wd === 6) beat(H(12), H(14), { place: "c1", act: "roll", len: between(150, 300) });
    if (wd === 0) beat(H(17), H(19), { place: "c1", act: "ceiling", len: between(40, 90) });
  } else if (story === "last") {   // いなくなる前の片付け
    if (wd % 2) beat(H(10), H(13), { place: "c2", act: "trash", len: between(20, 40) }); else beat(H(11), H(14), { place: "c3", act: "laundry", len: between(12, 20) });
    if (wd === 4) beat(H(15), H(16), { place: "c1", act: "write", len: between(60, 120) });
    if (wd === 0 || wd === 1) beat(H(15), H(16), { place: "c1", act: "window", len: between(120, 200) });
  }
  if (kind === "clean") { beat(H(10), H(11), { place: "c3", act: "laundry", len: between(12, 25) }); beat(H(11), H(12), { place: "c2", act: "trash", len: between(15, 30) }); beat(H(13), H(14), { place: "c2", act: "sink", len: between(20, 40) }); }
  if (kind === "away") beat(H(9), H(11), { out: true, len: between(300, 540), after: ["c1", "roll", between(30, 70)] });
  if (kind === "lazy") beat(H(14), H(15), { place: "c1", act: "roll", len: between(90, 200) });
  if (rare === "locked") beat(H(13), H(16), { out: true, len: between(60, 120), locked: between(35, 75) });   // 鍵をなくして、ドアの前にいる
  if (rare === "longbath") beat(H(17), H(18), { place: "c6", act: "bath", len: between(150, 200), then: ["c6", "towel", between(4, 9)] });
  if (rare === "vigil") beat(H(21), H(22), { place: "c3", act: "rail", len: between(100, 170) });
  if (story !== "night" && R() < 0.06) beat(H(11), H(15), { place: "c4", act: "box", len: between(4, 9), then: ["c1", "boxopen", between(20, 50)] });   // 実家から段ボール
  let outs = sick ? 0 : R() < 0.5 ? 1 : 0, meals = 0, bathed = false;
  const outing = (len, kit, after, dress, locked) => { if (dress) { segs.push([t, "c1", "suit"]); t += between(6, 15); }
    segs.push([t, "c4", "leave-" + kit]); t += between(4, 10); segs.push([t, "c5", "go-" + kit]); t += between(2, 5);
    segs.push([t, "out", ""]); t += len; segs.push([t, "c5", "walk-" + kit]); t += between(2, 5);
    segs.push([t, "c5", "door-" + kit]); t += locked || between(2, 6); segs.push([t, "c4", "home-" + kit]); t += between(4, 12);
    if (after) { segs.push([t, after[0], after[1]]); t += after[2]; } };
  t = wake;
  const end = Math.min(bed, 1440);
  if (arrives(day)) { segs.length = 0; segs.push([0, "out", ""], [H(13, 6), "c5", "walk-muf"], [H(13, 10), "c5", "door-muf"], [H(13, 14), "c4", "home-muf"], [H(13, 24), "c1", "boxopen"], [H(14, 10), "c1", "window"]); t = H(14, 40); }
  if (nightOut(day)) { const go = H(21) + between(0, 40); while (t < go) { const [, p, a] = pick(R, acts); if (a === "walk") { if (t < go - 60) outing(between(8, 25), "muf"); continue; } segs.push([t, p, a]); t += Math.min(between(15, 70), capOf(p, a) - Math.floor(R() * 3)); } t = go; outing(1440 - go + 600, nightOut(day)); }
  while (t < end) {
    const hr = t / 60, light = t > s.rise + 20 && t < s.set - 20, b = beats.find(x => !x.done && t >= x.from);
    if (sick) { segs.push([t, "c1", "sick"]); t += between(60, 200); if (t < end && R() < 0.5) { segs.push([t, "c2", "sink"]); t += between(5, 12); } continue; }
    if (b) { b.done = true; if (b.out) { outing(b.len, b.suit ? "tie" : "muf", b.after, b.dress, b.locked); continue; } segs.push([t, b.place, b.act]); t += b.len; if (b.then) { segs.push([t, b.then[0], b.then[1]]); t += b.then[2]; } continue; }
    if (outs > 0 && hr > 10 && hr < 18 && R() < 0.1) { outs--; outing(between(30, 180), "muf", R() < 0.6 ? ["c2", "bag", between(5, 12)] : null); continue; }
    if (((hr >= 7 && hr < 10 && meals < 1) || (hr >= 11.5 && hr < 14 && meals < 2) || (hr >= 18 && hr < 21.5 && meals < 3)) && R() < 0.5) {
      meals = hr < 10.5 ? 1 : hr < 15 ? 2 : 3; segs.push([t, "c2", "cook"]); t += between(10, 25); segs.push([t, "c1", "tea"]); t += between(10, 25); continue; }
    if (hr >= 20 && !bathed && t < end - 60 && R() < 0.22) { bathed = true; segs.push([t, "c6", "bath"]); t += between(18, 50); segs.push([t, "c6", "towel"]); t += between(3, 8); segs.push([t, "c1", "tea"]); t += between(10, 25); continue; }
    const [, place, act] = pick(R, acts.filter(a => (a[1] !== "c3" || light || R() < near)).map(a => (a[2] === "rail" && !light && near > 0.15 ? [a[0] * 2.2, a[1], a[2]] : a)));
    if (act === "walk") { if (t < end - 60) outing(between(8, 25), "muf"); continue; }   // 廊下に出るのは、近所まで行って帰るとき
    segs.push([t, place, act]); t += Math.min(8 + Math.floor(R() * R() * 120), capOf(place, act) - Math.floor(R() * 3));
  }
  if (story === "plain" && wd === 0 && R() < 0.4) segs.push([H(20), "c1", "drink"]);
  if (bed < 1440) segs.push([bed, "c1", sick ? "sick" : "sleep"]);
  const out = [];
  for (const x of segs.filter(x => x[0] < 1440).sort((a, b) => a[0] - b[0])) { const last = out[out.length - 1]; if (last && last[0] === x[0]) out[out.length - 1] = x; else if (!last || last[1] !== x[1] || last[2] !== x[2]) out.push(x); }
  const fine = [];   // 同じ行動の中でも、数分ごとに姿勢や向きが変わる
  out.forEach((x, i) => { const end = i + 1 < out.length ? out[i + 1][0] : 1440, n = VAR[baseOf(x[2])] || 1; if (n < 2 || x[1] === "out") { fine.push(x); return; }
    let t = x[0], last = -1; const slow = x[2] === "sleep";
    while (t < end) { let v = Math.floor(R() * n); if (v === last) v = (v + 1) % n; fine.push([t, x[1], vary(x[2], v)]); last = v; t += slow ? between(25, 70) : between(4, 14); } });
  const cut = (t0, len, x) => { const at = t0 + len, back = fine.reduce((q, y) => (y[0] <= at ? y : q), fine[0]), rest = fine.filter(y => y[0] < t0 || y[0] > at); rest.push([t0, ...x], [at, back[1], back[2]]); rest.sort((a, b) => a[0] - b[0]); fine.length = 0; fine.push(...rest); };
  if (rare === "visit" || rare === "outage") {   // 居間にいるときに、誰かが来る / ブレーカーが落ちる
    const from = rare === "visit" ? H(14) : Math.max(H(19), s.set + 20), n = fine.findIndex(x => x[1] === "c1" && x[0] >= from && x[0] < H(22) && !["sleep", "sick"].includes(baseOf(x[2])));
    if (n >= 0) { const t0 = fine[n][0] + 1, len = rare === "visit" ? 11 : 16 + Math.floor(R() * 20); cut(t0, len, ["c1", rare === "visit" ? "corner" : "outage"]); fine.event = [rare, t0, len]; } }
  if (day >= NEWLIFE) {   // 短い用事: トイレ（明かりだけが見える）と、廊下に来た猫
    const Q = rng(day * 313 + 5), at = m => fine.reduce((q, y) => (y[0] <= m ? y : q), fine[0]), ev = fine.event, clear = m => !ev || m + 6 < ev[1] || m > ev[1] + ev[2] + 2, near0 = m => fine.every(y => Math.abs(y[0] - m) > 1 || y[1] === at(m)[1]);
    for (let m = 60 + Math.floor(Q() * 160); m < 1430; m += 110 + Math.floor(Q() * 190)) {
      const s0 = at(m), len = 2 + Math.floor(Q() * 3), s1 = at(m + len), b = baseOf(s0[2]), asleep = b === "sleep" || b === "sick"; if (asleep && Q() < 0.6) continue;
      if ((s0[1] === "c1" || s0[1] === "c2") && (s1[1] === "c1" || s1[1] === "c2") && !["outage", "suit", "fridge"].includes(b) && clear(m) && m + len < 1439) cut(m, len, ["c6", asleep ? "toiletn" : "toilet"]);
    }
    if (hash(day * 59 + 21) < 0.07 && !sick) { const m = H(12) + Math.floor(Q() * 330), s0 = at(m), len = 5 + Math.floor(Q() * 6), s1 = at(m + len + 1); if (s0[1] === "c1" && s1[1] === "c1" && baseOf(s0[2]) !== "sleep" && clear(m)) { cut(m, len, ["c5", "petcat"]); } }
  }
  PLANS.set(day, fine); return fine;
};
const BIRTHDAY = [2, 3];   // 住人の誕生日（2月3日）。夜、小さなケーキ
const billOn = (day, min) => STORY(day) === "bill" && ((weekdayOf(day) === 1 && min >= H(12)) || [2, 3].includes(weekdayOf(day)) || (weekdayOf(day) === 4 && min < H(10)));   // 督促状がドアに挟まっている
const segOf = (now, zone) => { const k = clockOf(now, zone), segs = plan(k.day); return segs.reduce((s, x) => (x[0] <= k.min ? x : s), segs[0]); };
const STARES = new Set(["c1day", "c1lit", "c1dark", "c2day", "c2dark", "c3day", "c3dark", "c4day", "c4lit", "c5day", "c5lit", "c3lit"]);   // カメラを見つめる場面がある、部屋と明かり
const IDLE = { c1: ["tv", "tea", "window", "corner"], c2: ["sink", "fridge"], c3: ["rail", "sit"], c4: ["home"], c5: ["walk"], c6: ["towel"] };
const pickFrame = names => names.find(n => FRAMES.has(n));
const view = (now, zone) => {   // このカメラに今映るもの
  const k = clockOf(now, zone), [, place, act0] = segOf(now, zone), s = sun(k.day), night = k.min < s.rise || k.min >= s.set, wd = weekdayOf(k.day), code = ME.charCodeAt(1);
  const relax = place === "c1" && ["tea", "tv", "phone"].includes(baseOf(act0)), eve = k.min >= H(19) && k.min < H(23), on = (m, d) => k.mo === m && k.d === d;
  const act = relax && eve ? (on(...BIRTHDAY) ? "cake" : on(12, 24) ? "xmas" : on(12, 31) ? "soba" : act0) : act0;
  const b0 = baseOf(act), asleep = b0 === "sleep" || b0 === "sick", wander = (b0 === "fridge" || b0 === "stand") && k.min < H(5), late = k.min >= H(22) || k.min < H(5);
  // 家の明かり: 昼 / 点灯 / テレビやスマホの光だけ / 消灯（赤外線）
  const house = !night ? (wander ? "dark" : "day") : asleep || b0 === "outage" || (place === "c6" && b0 !== "toilet") || wander || place === "out" || (place === "c5" && ["go", "walk", "door"].includes(b0)) ? "dark" : place === "c1" && late && (b0 === "tv" || b0 === "phone") ? "glow" : "lit";
  const L = ME === "c3" ? (!night ? "day" : house === "lit" ? "lit" : "dark") : ME === "c5" ? (night ? "lit" : "day") : ME === "c6" ? (place === "c6" ? "lit" : night ? "dark" : "day") : house === "glow" && ME !== "c1" ? "dark" : house;
  const extra = [];
  const train = (k.min >= H(5) || k.min < 30 || (k.mo === 1 && k.d === 1)) && hash(k.day * 1440 + k.min) < 0.05; /* 大晦日の夜だけは、夜どおし走る */ if ((ME === "c3" || ME === "c1") && train) extra.push("train");   // 居間の窓からも見える
  const slotOf = Math.floor(k.min / (asleep ? 15 : 3)) * (asleep ? 5 : 1);
  // 同じ時刻の部屋を 5 台で撮った写真の名前: <カメラ>_x_<住人の居場所>_<行動>_<明かり>~<時間帯>。見えるかどうかは決めつけず、いつでも住人を置いて撮る
  const beside = () => place === ME || place === "out" || place === "c6" ? null : ME + "_x_" + place + "_" + (STARES.has(place + house) && IDLE[place].includes(b0) && hash(k.day * 72 + Math.floor(k.min / 20) * 7 + place.charCodeAt(1)) < 0.025 ? "stare" : act)
    + (extra.find(e => e !== "emptyh" && (ME === "c1" || pickFrame([ME + "_" + e + "_" + L]))) || "").replace(/^(?=.)/, "+") + "_" + (ME === "c2" && house === "glow" && b0 !== "tv" || ME === "c4" || ME === "c5" || house !== "glow" ? L : "glow") + "~" + slotOf;
  const seen = (f, here) => ({ frame: f, take: beside() || (here && !f.includes("_stare_") ? (ME === "c1" && place === ME && extra.includes("train") ? f.replace(/_(?=[a-z]+$)/, "+train_") : f) + "~" + slotOf : f.endsWith("_day") ? f + "~" + Math.floor(k.min / 30) * 10 : f), day: k.day, sea: seaFor(k.day), ir: (beside() || f).split("~")[0].endsWith("_dark"), here });
  const shots = (pre, l) => [act, plainOf(act), b0, b0 + "-muf", SUBST[b0]].filter(Boolean).map(a => pre + a + "_" + l);
  if (place === "c6" && (ME === "c2" || ME === "c4")) {   // 浴室にカメラは無い。入浴中は、すりガラスの戸から明かりだけが漏れる
    const f = pickFrame([ME + "_x_c6_bath_" + (!night ? "day" : b0 === "toilet" ? "lit" : "glow")]); if (f) return seen(f, false);
  }
  if (ME === "c5" && place === "c5" && b0 === "go" && PASS.has(k.day)) { const f = pickFrame(["c5_pass_" + L]); if (f) return seen(f, true); }
  if (place === ME) {
    const stare = IDLE[ME].includes(b0) && hash(k.day * 72 + Math.floor(k.min / 20) * 7 + code) < 0.025;
    const more = L === "glow" || L === "dark" ? ["lit", "day"] : L === "lit" ? ["dark", "day"] : ["lit"];
    const f = (stare && pickFrame([ME + "_stare_" + L])) || (L === "glow" && b0 === "tv" && k.min >= H(1) && k.min < H(4) && pickFrame([ME + "_tv4_glow"])) || pickFrame([L, ...more].flatMap(l => shots(ME + "_", l)));
    if (f) return seen(f, true);
  }
  const slot = hash(k.day * 97 + Math.floor(k.min / 20) * 13 + code * 5);   // このカメラの前で起きる、まれなこと
  if (ME === "c5" && APPLE(k.day)) { const t0 = H(21, 40) + Math.floor(hash(k.day * 3 + 8) * 110); if (k.min >= t0 && k.min < t0 + 4) extra.push("apple"); }
  if (ME === "c5" && slot < 0.012) extra.push("cat");
  const ev = plan(k.day).event; if (ME === "c5" && ev && ev[0] === "visit" && k.min >= ev[1] - 2 && k.min < ev[1] + 7) extra.push("visitor");
  if (ME === "c5" && billOn(k.day, k.min)) extra.push("notice"); else if (ME === "c5" && hash(k.day * 19 + 3) < 0.08 && k.min >= H(13) && k.min < H(17)) extra.push("parcel");
  if (ME === "c4" && STORY(k.day) === "job" && ((wd === 6 && k.min >= H(15)) || (wd === 0 && k.min < H(9)))) extra.push("tiebag");
  if (ME === "c1" && place === "c3") extra.push("emptyh");   // 半纏を着て出ているので、壁に無い
  if (place !== ME && place !== "out") {   // 隣の部屋にいる住人。撮り置きの写真を選ぶときは、見えるとわかっている場面だけ
    const f = pickFrame([act, plainOf(act)].map(a => ME + "_x_" + place + "_" + a + "_" + (house === "glow" ? "glow" : L))); if (f) return seen(f, true);
  }
  return seen(pickFrame([...extra, ...(ME === "c5" && place === "c6" ? ["x_c6_bath"] : []), "empty"].map(a => ME + "_" + a + "_" + L)) || ME + "_empty_day", false);   // 入浴中は、廊下の便所の小窓にも明かりがつく
};

// 日替わりの写真には「場面~時間帯」という名前の、数分ごとに仕草の違う写真がある（起きているとき 3 分、寝ているとき 15 分）
const isoOf = day => new Date(day * DAY).toISOString().slice(0, 10);
const NOSTOCK = new Set(__NEW__);   // 撮り置きの無い場面（日替わりの写真だけにある）
const dayOf = (ctx, v) => ctx.state.days?.[isoOf(v.day)], has = (d, n) => !d ? 0 : d.f.includes(" " + n + "* ") ? 2 : d.f.includes(" " + n + " ") ? 1 : 0;
const srcOf = (ctx, v, kind) => { const d = dayOf(ctx, v), n = [v.take, v.frame].find(x => has(d, x.slice(3))); return n ? DAYS + d.p + "/" + kind + "/" + n + ".jpg" : ASSETS + kind + "/" + v.sea + (NOSTOCK.has(v.frame) ? ME + "_empty_" + v.frame.split("_").pop().replace("glow", "dark") : v.frame) + ".jpg"; };
const pic = (ctx, v, w, h, square) => Image(srcOf(ctx, v, square ? "s" : "w"), { mode: "fill", width: w, height: h, media: true, label: "CAM" + CAM + " の映像、" + ((v.take.includes("_x_") && has(dayOf(ctx, v), v.take.slice(3)) || (v.here ? 2 : 1)) === 2 ? "住人がいる" : "無人") });
const history = (ctx, n) => {   // 動体検知の録画: 住人が映った場面だけ、新しい順にさかのぼって n 本
  const k = clockOf(ctx.now, ctx.timeZone), base = ctx.now - (k.min * 60 + k.sec) * 1000 - (ctx.now % 1000), cur = view(ctx.now, ctx.timeZone), seen = [];
  for (let d = 0; d >= -20 && seen.length < n; d--) { const segs = plan(k.day + d);
    for (let i = segs.length - 1; i >= 0 && seen.length < n; i--) { const s = segs[i]; if (s[1] !== ME) continue;
      const t = base + d * DAY + (s[0] + 1) * 60000; if (t >= ctx.now) continue;
      const v = view(t, ctx.timeZone); if (v.here && v.frame !== cur.frame && !seen.some(x => x.frame === v.frame)) seen.push(v); } }
  return seen; };
const two = n => String(n).padStart(2, "0");

// 防犯カメラの焼き込み文字: 5x7 のビットマップ字形を、白い字と黒い縁の2枚の Dots で描く
const GLYPH = { "0": [".###.","#...#","#..##","#.#.#","##..#","#...#",".###."], "1": ["..#..",".##..","..#..","..#..","..#..","..#..",".###."], "2": [".###.","#...#","....#","...#.","..#..",".#...","#####"],
  "3": ["#####","...#.","..#..","...#.","....#","#...#",".###."], "4": ["...#.","..##.",".#.#.","#..#.","#####","...#.","...#."], "5": ["#####","#....","####.","....#","....#","#...#",".###."],
  "6": ["..##.",".#...","#....","####.","#...#","#...#",".###."], "7": ["#####","....#","...#.","..#..",".#...",".#...",".#..."], "8": [".###.","#...#","#...#",".###.","#...#","#...#",".###."],
  "9": [".###.","#...#","#...#",".####","....#","...#.",".##.."], "-": [".....",".....",".....","#####",".....",".....","....."], ":": [".....","..#..","..#..",".....","..#..","..#..","....."], " ": [".....",".....",".....",".....",".....",".....","....."],
  A: [".###.","#...#","#...#","#####","#...#","#...#","#...#"], C: [".###.","#...#","#....","#....","#....","#...#",".###."], D: ["####.","#...#","#...#","#...#","#...#","#...#","####."],
  E: ["#####","#....","#....","####.","#....","#....","#####"], F: ["#####","#....","#....","####.","#....","#....","#...."], H: ["#...#","#...#","#...#","#####","#...#","#...#","#...#"],
  I: [".###.","..#..","..#..","..#..","..#..","..#..",".###."], M: ["#...#","##.##","#.#.#","#.#.#","#...#","#...#","#...#"], N: ["#...#","#...#","##..#","#.#.#","#..##","#...#","#...#"],
  O: [".###.","#...#","#...#","#...#","#...#","#...#",".###."], R: ["####.","#...#","#...#","####.","#.#..","#..#.","#...#"], S: [".####","#....","#....",".###.","....#","....#","####."],
  K: ["#...#","#..#.","#.#..","##...","#.#..","#..#.","#...#"], B: ["####.","#...#","#...#","####.","#...#","#...#","####."], L: ["#....","#....","#....","#....","#....","#....","#####"], Y: ["#...#","#...#",".#.#.","..#..","..#..","..#..","..#.."],
  T: ["#####","..#..","..#..","..#..","..#..","..#..","..#.."], U: ["#...#","#...#","#...#","#...#","#...#","#...#",".###."], W: ["#...#","#...#","#...#","#.#.#","#.#.#","#.#.#",".#.#."] };
const osdText = (str, px, label, offset, right) => {   // 焼き込み文字。"\n" で行を分ける（Dots は 72 列までなので 1 行 12 字まで）。黒い影を 1 ドットずらす
  const lines = str.split("\n"), cols = Math.max(...lines.map(l => l.length)) * 6 - 1, rows = lines.length * 9 - 2, ink = Array(rows * cols).fill(0);
  lines.forEach((line, li) => { const x0 = right ? cols - (line.length * 6 - 1) : 0;
    [...line].forEach((ch, i) => (GLYPH[ch] || GLYPH[" "]).forEach((row, y) => [...row].forEach((v, x) => { if (v === "#") ink[(li * 9 + y) * cols + x0 + i * 6 + x] = 1; }))); });
  return Dots({ data: ink, columns: cols, gap: 0, shape: "square", color: "#F4F4F4", empty: "clear", width: cols * px, height: rows * px, shadow: { color: "#000000", radius: 0, x: px, y: px }, label, ...(offset ? { offset } : {}) }); };
const OSD = { font: 15, weight: "heavy", design: "monospaced", color: "#F4F4F4", shadow: { color: "#000000", radius: 0, x: 1.2, y: 1.2 }, lineLimit: 1, fixedSize: true };
const stamp = ctx => { const k = clockOf(ctx.now, ctx.timeZone), mid = ctx.now - (k.min * 60 + k.sec) * 1000 - (ctx.now % 1000);
  return { date: k.y + "-" + two(k.mo) + "-" + two(k.d), wd: ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"][weekdayOf(k.day)], time: two(Math.floor(k.min / 60)) + ":" + two(k.min % 60) }; };

widget = {
  layout: 2,
  initialState: { days: {}, show: 0, rec: 0 },
  async load(ctx) {   // 今日と明日の写真があるかを見る。取れないときは撮り置きの写真で続く
    try { const r = await fetch(DAYS + "index.json"); if (!r.ok) return;
      const all = await r.json(), days = {}; for (const [d, x] of Object.entries(all.days)) if (Math.abs(Date.parse(d) / DAY - clockOf(ctx.now, ctx.timeZone).day) < 1.5) days[d] = { p: x.path, f: " " + x.frames.filter(n => n.startsWith(ME + "_")).map(n => n.slice(3) + ((x.vis ? x.vis.includes(n) : n.includes("_x_")) ? "*" : "")).join(" ") + " " };
      ctx.state.days = days; } catch (e) { console.log("days", String(e)); }
  },
  refreshMinutes: 15,
  timeline(ctx) {   // 1 分ごと: 焼き込みの時計と場面の切り替わり
    const k = clockOf(ctx.now, ctx.timeZone), next = ctx.now - k.sec * 1000 - (ctx.now % 1000) + 60000 + 500;
    // ホーム画面は 1 時間分の写真をまとめて抱えるので、多いと灰色になる。最初の 15 分は細かく、その先は場面が変わるときを中心にして、全部で 9 枚までにする
    const kind = v => { const b = v.take.split("~")[0], h = b.includes("_x_") ? has(dayOf(ctx, v), v.take.slice(3)) : 0; return (h === 2 ? b : h === 1 ? ME + "_empty" + (b.match(/\+[a-z]+/) || [""])[0] + "_" + b.split("_").pop() : v.frame).replace(/\d+(?=[_+-])/g, ""); }, url = v => srcOf(ctx, v, "w"), first = view(ctx.now, ctx.timeZone), held = new Set([url(first)]);
    let show = ctx.now, last = first, since = 0; const out = [];
    for (let i = 0; i < 60; i++) { const t = next + i * 60000, v = view(t, ctx.timeZone), u = url(v), moved = kind(v) !== kind(last);
      if (held.has(u) ? moved || i < 15 : held.size < (moved ? 9 : 7) && (moved || (u !== url(last) && (i < 15 || i - since >= 15)))) { held.add(u); show = t; last = v; since = i; }
      out.push({ at: t, state: { show, rec: ctx.now } }); }
    return out;
  },
  render(ctx) {
    const W = ctx.width, Hh = ctx.height, f = ctx.family, near = t => (t && ctx.now >= t && ctx.now - t < 3700000 ? t : ctx.now), v = view(near(ctx.state.show), ctx.timeZone), st = stamp(ctx), px = f === "small" ? 1.8 : 2;
    const root = { containerBackground: { linear: ["#000000", "#000000"] }, fullBleed: true, padding: 0, color: "#FFFFFF", tint: "#FFFFFF", design: "monospaced", ...FULL };
    const topStr = f === "small" ? st.time : st.date + "\n" + st.wd + " " + st.time, camStr = f === "small" ? (v.ir ? "IR " : "") + "CAM" + CAM : (v.ir ? "IR " : "") + "CAM" + CAM + "\n" + TITLE;
    const wOf = str => (Math.max(...str.split("\n").map(l => l.length)) * 6 - 1) * px, hOf = str => (str.split("\n").length * 9 - 2) * px;
    // 部品を減らすため、文字は topLeading の ZStack の中で offset で置く（1 分ごとに 60 枚描くので）
    const ov = (w, h) => ZStack({ width: w, height: h, align: "topLeading" }, pic(ctx, v, w, h, f === "small"),
      osdText(topStr, px, topStr.replace("\n", " "), { x: 20, y: 20 }), osdText(camStr, px, camStr.replace("\n", " "), { x: w - 20 - wOf(camStr), y: h - 20 - hOf(camStr) }, true));
    if (f !== "large" && f !== "extraLarge") return ZStack({ ...root }, ov(W, Hh));
    // large / extraLarge: 上にライブ映像、下に動体検知の録画 3 本（住人が映った場面だけ、新しい順）
    const rec = history({ ...ctx, now: near(ctx.state.rec), timeZone: ctx.timeZone, state: ctx.state }, 3), gap = 2, tw = (W - gap * 2) / 3, th = f === "large" ? tw * 0.62 : tw * 0.95;
    const cell = r => r ? Image(srcOf(ctx, r, f === "large" ? "w" : "s"), { mode: "fill", width: tw, height: th, media: true, label: "録画" }) : Rectangle({ fill: "#0B0B0B", width: tw, height: th });
    return VStack({ ...root, spacing: gap }, ov(W, Hh - th - gap), HStack({ spacing: gap }, ...[0, 1, 2].map(j => cell(rec[j]))));
  },
  extraWide: ctx => widget.render(ctx),
};
