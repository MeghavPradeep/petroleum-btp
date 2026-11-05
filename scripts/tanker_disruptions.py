"""Detect sustained drops in n_tanker per chokepoint vs a trailing baseline."""
import pandas as pd
d = pd.read_csv('data/portwatch_chokepoints_global (1).csv', parse_dates=['date'])
p = d.pivot_table(index='date', columns='portname', values='n_tanker').asfreq('D')
r7 = p.rolling(7, min_periods=5).mean()
base = p.shift(7).rolling(90, min_periods=60).median()  # pre-window baseline, no overlap with r7
dev = r7 / base - 1
rows = []
for c in p:
    if base[c].median() < 5: continue  # tiny-count straits are pure noise
    hit = dev[c] < -0.35
    grp = (hit != hit.shift()).cumsum()
    for _, g in dev[c][hit].groupby(grp[hit]):
        if len(g) < 5: continue
        rows.append(dict(chokepoint=c, start=g.index[0].date(), end=g.index[-1].date(), days=len(g),
                         baseline=round(base[c][g.index[0]], 1), worst_dev=round(g.min()*100, 1),
                         worst_day=g.idxmin().date()))
out = pd.DataFrame(rows).sort_values('worst_dev')
print(out.to_string())

# --- event study: fixed pre-event baseline, every chokepoint ---
EVENTS = [  # (event, date, post-window days, primary chokepoints)
    ("Ever Given grounds in Suez Canal (refloated 29 Mar)", "2021-03-23", 14, ["Suez Canal"]),
    ("Russia invades Ukraine", "2022-02-24", 60, ["Kerch Strait", "Bosporus Strait"]),
    ("Panama Canal drought: draft limits/slot cuts", "2023-08-01", 180, ["Panama Canal"]),
    ("Houthi Red Sea campaign: majors pause Red Sea transits", "2023-12-15", 120, ["Bab el-Mandeb Strait", "Suez Canal"]),
    ("Volgoneft-212/239 tankers wrecked in Kerch Strait storm", "2024-12-15", 30, ["Kerch Strait"]),
    ("Israel-Iran 12-day war", "2025-06-13", 14, ["Strait of Hormuz"]),
    ("US/Israel strike Iran; IRGC declares Hormuz closed (2 Mar)", "2026-02-28", 120, ["Strait of Hormuz"]),
    ("Russia FSB suspends Kerch passage after drone strikes", "2026-07-10", 30, ["Kerch Strait"]),
    ("Houthis declare maritime blockade on Saudi tankers", "2026-07-22", 30, ["Bab el-Mandeb Strait", "Suez Canal"]),
]
res = []
for name, dt, win, prim in EVENTS:
    t = pd.Timestamp(dt)
    pre = p.loc[t - pd.Timedelta(days=60): t - pd.Timedelta(days=8)].mean()
    post = p.loc[t: t + pd.Timedelta(days=win - 1)]
    for c in p:
        b = pre[c]
        chg = post[c].mean() / b - 1
        if c not in prim and (b < 8 or abs(chg) < 0.2): continue  # spillover: material straits, >=20% move
        if c not in prim and c == 'Strait of Hormuz' and t > pd.Timestamp('2026-03-01'): continue  # still closed, not spillover
        r = r7[c].loc[t: t + pd.Timedelta(days=win - 1)]
        after = r7[c].loc[r.idxmin():]  # recovery measured from the trough
        rec = after[after >= 0.9 * b]
        res.append(dict(event=name, event_date=dt, chokepoint=c, role="primary" if c in prim else "spillover",
            baseline_tankers_per_day=round(b, 1), window_days=win, avg_tankers_per_day_in_window=round(post[c].mean(), 1),
            pct_change_window=round(chg * 100, 1), worst_7d_avg=round(r.min(), 1), worst_7d_pct=round((r.min() / b - 1) * 100, 1),
            worst_7d_end_date=r.idxmin().date(), days_below_80pct_of_baseline=int((r < 0.8 * b).sum()),
            lost_tanker_transits=round(b * win - post[c].sum()), recovery_to_90pct_date=rec.index[0].date() if len(rec) else "not recovered by 2026-08-23"))
ev = pd.DataFrame(res)
sev = lambda x: "extreme" if x <= -75 else "severe" if x <= -40 else "moderate" if x <= -15 else "mild/none" if x < 15 else "rerouting gain"
ev["severity"] = [("rerouting gain" if w >= 15 else sev(x)) for w, x in zip(ev.pct_change_window, ev.worst_7d_pct)]
ev = ev[~((ev.event_date == "2026-07-10") & (ev.role == "spillover"))]  # Red Sea drop belongs to the 22 Jul Houthi event
ev.to_csv("data/tanker_disruption_events.csv", index=False)
print(ev.drop(columns=["event"]).to_string())

# --- full episode catalogue (looser cut) with attributed causes ---
CAUSES = {  # (chokepoint, 'YYYY-MM' of start) -> (cause, confidence)
    ("Cape of Good Hope", "2020-03"): ("COVID-19 oil demand collapse", "likely"),
    ("Lombok Strait", "2020-03"): ("COVID-19 oil demand collapse", "likely"),
    ("Tsugaru Strait", "2020-04"): ("COVID-19 oil demand collapse", "likely"),
    ("Suez Canal", "2020-06"): ("COVID demand trough + OPEC+ 9.7 mb/d cut (from May 2020)", "likely"),
    ("Suez Canal", "2020-07"): ("COVID demand trough + OPEC+ 9.7 mb/d cut (from May 2020)", "likely"),
    ("Yucatan Channel", "2021-02"): ("Winter Storm Uri shuts Texas Gulf Coast refineries/ports", "confirmed"),
    ("Suez Canal", "2021-03"): ("Ever Given grounding", "confirmed"),
    ("Bab el-Mandeb Strait", "2021-03"): ("Ever Given grounding (queue backs up south)", "confirmed"),
    ("Bosporus Strait", "2022-04"): ("Drifting Ukraine-war mines; Bosporus suspended 26 Mar 2022", "likely"),
    ("Luzon Strait", "2022-09"): ("Typhoon Hinnamnor", "likely"),
    ("Luzon Strait", "2023-05"): ("Super Typhoon Mawar", "likely"),
    ("Bab el-Mandeb Strait", "2024-01"): ("Houthi Red Sea campaign", "confirmed"),
    ("Suez Canal", "2024-01"): ("Houthi Red Sea campaign", "confirmed"),
    ("Panama Canal", "2024-01"): ("Panama drought: slot cuts at their tightest", "confirmed"),
    ("Bab el-Mandeb Strait", "2024-06"): ("Houthi escalation (MV Tutor sunk 12 Jun 2024)", "likely"),
    ("Luzon Strait", "2024-07"): ("Typhoon Gaemi", "likely"),
    ("Luzon Strait", "2024-09"): ("Typhoon Krathon", "likely"),
    ("Bab el-Mandeb Strait", "2026-07"): ("Houthi blockade on Saudi tankers", "confirmed"),
    ("Bab el-Mandeb Strait", "2026-08"): ("Houthi blockade on Saudi tankers", "confirmed"),
}
cat = []
for c in p:
    if c == "Kerch Strait" or base[c].median() < 5: continue  # Kerch: 1-3/day post-2023, % moves are noise
    hit = dev[c] < -0.25
    grp = (hit != hit.shift()).cumsum()
    for _, g in dev[c][hit].groupby(grp[hit]):
        if len(g) < 4: continue
        s = g.index[0]
        if c == "Strait of Hormuz" and s > pd.Timestamp("2026-02-27"): continue  # inside the closure itself
        b = base[c][s]
        cause, conf = CAUSES.get((c, s.strftime("%Y-%m")), ("seasonal winter weather (pattern, not verified per date)", "pattern")
                                 if c == "Tsugaru Strait" and s.month in (11, 12, 1, 2) else ("unexplained", "none"))
        cat.append(dict(chokepoint=c, start=s.date(), end=g.index[-1].date(), days_below_75pct=len(g),
                        baseline_tankers_per_day=round(b, 1), avg_7d_during=round(r7[c][g.index].mean(), 1),
                        worst_pct=round(g.min() * 100, 1), worst_day=g.idxmin().date(),
                        lost_tanker_transits=round((b - r7[c][g.index]).sum()), cause=cause, confidence=conf))
cat = pd.DataFrame(cat).sort_values("start")
cat.to_csv("data/tanker_disruption_episodes_all.csv", index=False)
print(cat.confidence.value_counts().to_string())
