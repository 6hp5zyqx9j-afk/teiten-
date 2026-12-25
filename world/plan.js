// 明日と明後日に映る場面を集めて plan.json を書く: node world/plan.js <出力> [YYYY-MM-DD ...]
const fs = require("fs"), path = require("path"), root = path.join(__dirname, "..");
const scenes = JSON.parse(fs.readFileSync(path.join(root, "render/scenes.json"), "utf8")), names = Object.keys(scenes), ZONE = "Asia/Tokyo", DAY = 86400000;
const tpl = fs.readFileSync(path.join(__dirname, "widget_template.js"), "utf8").replace(/^widget = /m, "var widget = ");
const cams = [1, 2, 3, 4, 5].map(c => new Function(tpl.replaceAll("__CAM__", "0" + c).replaceAll("__ME__", "c" + c).replaceAll("__ROOM__", "").replaceAll("__NEW__", "[]").replaceAll("__FRAMES__", JSON.stringify(names.filter(n => n.startsWith("c" + c + "_")))) + ";return { view, STORY, RARE, lifeOf, nextLit, nextAway, arrives, weekdayOf, hash, isoOf };")());
const W = cams[0], jst = iso => Date.parse(iso + "T00:00:00+09:00"), dayNo = iso => Date.parse(iso + "T00:00:00Z") / DAY, START = dayNo("2026-12-22");

let RAIN = [];   // これまでに雨や雪が降った日
const done = async () => { try { const I = await (await fetch(`https://raw.githubusercontent.com/${process.env.GITHUB_REPOSITORY}/days/index.json`)).json(); RAIN = I.rain || []; return I.days; } catch { return {}; } };   // 控えの回は、もう撮れている日を飛ばす
const CLOUD = {};   // 0 快晴 … 1 本曇り
const weather = async (left = 5) => {   // 東京の予報（Open-Meteo）。混んでいたら間をあけて取り直す。だめなら晴れ扱い
  try { const r = await fetch("https://api.open-meteo.com/v1/forecast?latitude=35.68&longitude=139.69&daily=rain_sum,snowfall_sum,cloud_cover_mean&timezone=Asia%2FTokyo&forecast_days=5"); if (!r.ok) throw Error(r.status);
    const d = (await r.json()).daily, out = {}; d.time.forEach((t, i) => { CLOUD[t] = Math.max(0, Math.min(1, ((d.cloud_cover_mean?.[i] ?? 0) - 35) / 60)); out[t] = d.snowfall_sum[i] >= 1 ? "雪" : d.rain_sum[i] >= 60 && +t.slice(5, 7) >= 7 && +t.slice(5, 7) <= 10 ? "台風" : d.rain_sum[i] >= 3 ? "雨" : ""; }); return out; }
  catch (e) { if (left > 1) { await new Promise(r => setTimeout(r, 20000)); return weather(left - 1); } console.log("天気なし:", String(e)); return {}; } };
const stateOf = (iso, sky) => {   // その日の部屋と住人
  const n = dayNo(iso), age = n - START, mo = +iso.slice(5, 7), dd = +iso.slice(8), wd = W.weekdayOf(n), st = W.STORY(n), late = wd === 0 || wd >= 5;
  const life = W.lifeOf(n), sinceIn = life.w < 44 ? age : age - (life.w - life.k) * 7 + 3, span = life.w < 44 ? 300 : life.len * 7;   // いまの住人が来てからの日数
  const moved = life.end && wd >= 5 || life.end && wd === 0, plantAge = moved ? 0 : Math.max(0, sinceIn) / span, plant = plantAge < 0.04 ? 0 : plantAge < 0.15 ? 1 : plantAge < 0.5 ? 2 : plantAge < 0.8 ? 3 : 4;   // 鉢は住人と同じだけ生きる: 芽が出て、育って、咲いて、しおれて、空の鉢。次の住人が来ると芽が出ている
  const back = k => W.STORY(n - k), ran = k => { let c = 0; while (c < k && back(c) === st) c++; return c; };   // 同じ暮らしが続いた日数
  const mess = st === "gone" || st === "last" || moved ? 0 : st === "wait" ? (late ? 2 : wd >= 3 ? 1 : 0) : st === "job" && (wd === 0 || wd === 6) ? 2 : st === "cold" && wd >= 3 ? 1 : st === "bill" ? (ran(14) > 9 ? 3 : ran(14) > 4 ? 2 : 1) : (st === "night" || st === "work") && ran(21) > 9 ? (ran(21) > 16 ? 2 : 1) : 0;
  const newyear = mo === 1 && dd <= 7, show = ["植物_" + plant, "段ボール_引越し"]; if (!newyear) show.push("家族写真"); if (sky) show.push("WEATHER_" + sky); if (W.nextLit(n)) show.push("隣_灯り"); if ((W.nextAway(n) || W.hash(n * 29 + 9) < 0.3)) show.push("隣_荷物");
    const old = age >= 4, add = (c, x) => { if (old && c) show.push(x); };   // 2026-12-26 から
  add(st === "gone" || st === "bill", "郵便受け_" + (st === "gone" ? wd - 1 : Math.min(3, 1 + Math.floor(ran(14) / 4)))); add(st === "job" && wd >= 3 && wd <= 6, "証明写真"); add(st === "work" || back(3) === "work", "スーツ・ハンガー");
  add(mo * 100 + dd >= 326 && mo * 100 + dd <= 412, "春_花びら"); add(W.hash(n * 37 + 1) < 0.09, "向かい_人影"); add(newyear, "正月_年賀状"); add(st === "cold" && wd >= 2 && wd <= 5, "枕元の皿"); add(mo === 1 && dd > 7 || mo === 2, "冬_カイロ"); add((mo === 7 || mo === 8) && wd === 6, "夏_そうめん"); add((mo === 10 || mo === 11) && wd === 6 && st !== "gone", "秋_鍋");
  const sold = life.w < 44 && iso >= "2027-07-22" && iso < "2027-09-08";   // テレビを手放している夏
  const ripe = moved ? 0 : life.w < 44 ? Math.min(1, 0.5 + 0.5 * Math.max(0, age) / 300) : Math.min(1, Math.max(0, sinceIn) / span);
  return { cloud: sky ? 1 : +(CLOUD[iso] ?? 0).toFixed(2), month: mo, newyear, ripe: +ripe.toFixed(4), mess, sky, story: st, show, gone: sold ? ["家具_テレビ"] : [] }; };

// 住人がいる部屋の場面を、そのまま別のカメラから撮る設定にする: c3_x_c1_tea+train_lit
const beside = (name, cam, cams, t) => { const [, me, place, act, extra, light] = name.match(/^(c\d)_x_(c\d)_([^+]+?)(?:\+([a-z]+))?_([a-z]+)$/), main = cams[+place[1] - 1].view(t, ZONE).frame, own = scenes[`${me}_x_${place}_${act}_${light}`];
  const b = scenes[main], e = extra === "train" ? { show: ["通過する電車"], hide: [] } : extra && (scenes[`${me}_${extra}_${light}`] || scenes[`${me}_${extra}_day`]), hung = place === "c3" ? scenes.c1_emptyh_day : null; if (!main.startsWith(place + "_") || !b.res) throw Error("居場所の場面がない: " + name + " ← " + main);
  return { ...(own || b), ...(e?.apple ? { apple: e.apple } : {}), cam, light, facecam: b.cam, res: b.res, show: [...new Set([...(own || b).show, ...(e?.show || [])])], hide: [...new Set([...(own || b).hide, ...(e?.hide || []), ...(hung?.hide || [])])] }; };

(async () => {
  const [out, ...args] = process.argv.slice(2), now = Date.now() + 9 * 3600000, day = i => new Date(now + i * DAY).toISOString().slice(0, 10), past = await done(), have = args.length ? {} : past, again = !process.env.SKIP_DONE, sky = await weather();
  const plan = { days: {}, shots: [], scenes: {}, rain: [...new Set([...RAIN, ...Object.keys(sky).filter(d => sky[d])])] };
  for (const iso of args.length ? args : [0, 1, 2].map(day)) { const s = stateOf(iso, sky[iso] || ""), used = new Set(), t0 = jst(iso);
    const full = args.length > 0 || iso !== day(2);   // 今日と明日の分は数分ごとの仕草まで。明後日の分は控えなので場面ごとに1枚
    s.asleep = []; for (let m = 0, on = false; m <= 1440; m++) { const z = m < 1440 && /_(sleep|sick)\d*_/.test(cams[0].view(t0 + m * 60000, ZONE).frame); if (z !== on) { if (z) s.asleep.push([m, 1440]); else s.asleep[s.asleep.length - 1][1] = m; on = z; } }   // 寝ている時間。カーテンを閉める
    const made = {}, lost = new Set(); for (let m = 0; m < 1440; m++) for (const [i, c] of cams.entries()) { const v = c.view(t0 + m * 60000, ZONE); used.add(v.frame); if (!full) continue; used.add(v.take);
      if (/_x_c[1-5]_.*~/.test(v.take)) try { made[v.take.split("~")[0]] ??= beside(v.take.split("~")[0], "CAM0" + (i + 1), cams, t0 + m * 60000); } catch (e) { used.delete(v.take); if (!lost.has(e.message)) lost.add(e.message), console.log(iso, e.message); } }
    for (const f of used) if (/^c1_(?!x_)[^~]*\+train_/.test(f)) { const b = f.split("~")[0], m = scenes[b.replace("+train", "")]; made[b] = { ...m, show: [...m.show, "通過する電車"] }; }   // 居間の窓の外を電車が通る
    // GitHub の開始は何時間も遅れて日付をまたぐことがある。今日の分と控えの回は、足りない写真があるときだけ撮る。明日と明後日は、毎日の回で新しい予報とモデルで撮り直す
    let shots = [...used].sort();
    if (!args.length && (iso === day(0) || !again || !(iso in sky)) && have[iso]) { const got = new Set(have[iso].frames), past = iso === day(0) ? Math.floor((now - Date.parse(iso)) / 60000) : 0, soon = new Set();
      for (let m = past; m < 1440; m++) for (const c of cams) { const v = c.view(t0 + m * 60000, ZONE); soon.add(v.frame); if (full) soon.add(v.take); }   // 今日は、これから映る分だけ
      shots = shots.filter(f => soon.has(f) && !got.has(f)); if (!shots.length) { console.log(iso, "撮影ずみ"); continue; } console.log(iso, "足りない写真:", shots.length); s.partial = true; }
    plan.days[iso] = s; s.scenes = {}; for (const f of shots) { plan.shots.push([iso, f]); const b = f.split("~")[0]; if (made[b]) s.scenes[b] = made[b]; else plan.scenes[b] = scenes[b]; }
    console.log(iso, s.story, "天気:" + (s.sky || (s.cloud > 0.6 ? "曇り" : s.cloud > 0.2 ? "晴れ時々曇り" : "晴れ")), "熟れ:" + s.ripe, "散らかり:" + s.mess, "植物:" + s.show[0], shots.length + "枚"); }
  fs.writeFileSync(out, JSON.stringify(plan));
  if (process.env.GITHUB_OUTPUT) fs.appendFileSync(process.env.GITHUB_OUTPUT, `any=${plan.shots.length > 0}\n`);
})();
