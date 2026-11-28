# How to Structure Your BTP Report: An Advisor's Guide

This guide describes the structure, section order and writing pattern of a well-organised B.Tech Project (BTP) report (about 25 pages). It is written for a half-way report of an empirical, data-driven project. **The report itself never says that it is interim or that the project is incomplete:** do not use "interim", "so far", "to date", "at this stage", "next phase" or "planned" about the study. For each section it states **what it is for**, **what to include**, and **how to write it**.

> Sections marked **[To discuss]** contain my suggestions. We will settle them in the coming chat.

---

## 0. Overall Architecture at a Glance


| Part         | Section                                   | Roman/Arabic numbering | Approx. length |
| ------------ | ----------------------------------------- | ---------------------- | -------------- |
| Front matter | Title page                                | none                   | 1 page         |
|              | Declaration                               | ii                     | 1 page         |
|              | Certificate                               | iii                    | 1 page         |
|              | Acknowledgements                          | iv                     | 1 page         |
|              | Contents                                  | v–vi                   | 1–2 pages      |
|              | List of Symbols and Abbreviations         | vii                    | 1 page         |
|              | Abstract                                  | viii                   | 1 page         |
| Main body    | Ch. 1 Introduction (motivation only)      | 1                      | ~1 page        |
|              | Ch. 2 Literature Review and Research Gap  | 2                      | ~4 pages       |
|              | Ch. 3 Research Questions                  | 6                      | ~1 page        |
|              | Ch. 4 Prerequisites for the Methodology   | 7                      | ~3 pages       |
|              | Ch. 5 Data                                | 10                     | ~3–4 pages     |
|              | Ch. 6 Methodology                         | 13                     | ~3 pages       |
|              | Ch. 7 Results                             | 16                     | ~7–8 pages     |
|              | Ch. 8 Conclusions                         | 23                     | ~½ page        |
|              | Ch. 9 Future Work                         | 24                     | ~1–2 pages     |
| Back matter  | References                                |                        | 1–2 pages      |
|              | Appendices A, B, C                        |                        | 2–3 pages      |


**Pagination rule:** front matter uses lowercase Roman numerals (ii, iii, …); the main body restarts at Arabic 1 from Chapter 1.

**The storyline the structure follows:**
*Why this matters → what is already known → the gap → what we ask → the concepts needed to follow our methods → the data → what we did to the data → what we found → what the limits are → what could be studied next.*

Each chapter answers exactly one of those questions. Keep it that way. Note that the gap is **not** stated in the introduction: it is *identified from the literature review*, at its end, and the research questions then respond to it.

---

## 1. Front Matter

### 1.1 Title Page

**Purpose:** Formal identification of the work.
**Include, in this order, centred:**

1. Full title of the project (bold, large; descriptive, states *what is studied* in *which setting* using *what evidence*).
2. The line "A Report submitted in partial fulfilment of the requirements for the degree of".
3. Degree name (Bachelor of Technology), bold.
4. "by", then **Meghav Pradeep** (bold), with roll number **23CH3FP09** below it. This is a single-author title page: do not add a project partner name or placeholder.
5. "under the supervision of", then **Dr. Anwesha Aditya** (bold), followed by "Associate Professor, Department of Humanities and Social Sciences" and "Indian Institute of Technology Kharagpur".
6. Your department.
7. **INDIAN INSTITUTE OF TECHNOLOGY KHARAGPUR** in capitals (bold), with city/PIN and country.
8. Month and year of submission (bold).

**Tip:** No page number, no decoration. Keep it clean and symmetric.

**Author and supervisor block to use:**

> by
>
> **Meghav Pradeep**
>
> 23CH3FP09
>
> under the supervision of
>
> **Dr. Anwesha Aditya**
>
> Associate Professor
>
> Department of Humanities and Social Sciences
>
> Indian Institute of Technology Kharagpur (IIT Kharagpur)

### 1.2 Table of Contents

**Purpose:** Navigation.
**Structure:** Lists, with page numbers and dotted leaders, in this order: Declaration, Certificate, Acknowledgements, List of Symbols and Abbreviations, Abstract, then every chapter with its numbered sections (1.1, 1.2 …) and subsections, then References, then lettered Appendices (A, B, C). Chapter lines are bold; sections are indented. Auto-generate it from heading styles (LaTeX or Word) so it never goes out of sync.

### 1.3 Abstract

**Purpose:** A short overview of the report (about 120–150 words) for a reader who wants to know what it is about.
**Structure (two or three short paragraphs + keywords):**

1. **Problem and gap** (1–2 sentences): why the topic matters and what the literature leaves open.
2. **Method** (2–3 sentences): name the data, how disruptions are identified, the families of tests used and how false alarms are controlled.
3. **Overall result and next step** (2–3 sentences): the main finding, stated in words, with its limit, and the natural extension of the study. Include a null result if it is the main message. No statements about unfinished tasks or unavailable data.
4. **Keywords:** 6–8 terms separated by semicolons.

**Rules:**

- **No numbers:** no statistics, percentages, p-values, counts or dates, whether written in digits or in words. Name events without their year, and markets without numbered index names (write "Indian equity indices").
- **Overview only:** no individual results table in prose, no parameter values, no list of events.
- **Mention the method.** A reader should know from the abstract how the question was answered.

**Tip:** Write it last. Every claim in the abstract must agree with the body.

---

## 2. Chapter 1 — Introduction (Motivation Only)

**Purpose:** Make the reader care. This chapter answers one question: *why is this topic worth studying, and why now?* It is short (about one page, 4–5 paragraphs). It does not say what the literature has or has not done, and it does not state a gap. The gap is earned in Chapter 2, so the introduction must end on an open practical question that Chapter 2 then takes up.

### 1.1 Motivation: paragraph-by-paragraph template

Write it as a funnel from the wide world down to one practical question.

**Paragraph 1: The big picture.**
- Start with the real-world system your topic sits in, in plain language (for example, how a large share of a key commodity depends on a few routes, and how heavily a country relies on it).
- Use at most one or two cited framing facts.
- Do not open with a definition or with "In recent years…".

**Paragraph 2: What is at stake.**
- Say what is affected if that system is disturbed: prices, currencies, inflation, markets, energy security.
- Keep it general. No dates, no episode names, no numbers beyond the framing facts above.

**Paragraph 3: Why it matters now (the current-world link).**
- Tie the topic to something the reader recognises from today. This is the paragraph that stops the introduction reading as filler, so make it specific. "Energy flows are increasingly used as instruments of policy" is concrete. "Oil is important" is filler.
- Choose one or two angles that are truest for your work:
  - **Energy security and geopolitics:** a more fragmented world where energy flows are used as instruments of policy.
  - **Resilience of global supply chains:** the cost of a concentrated route failing, which firms and governments now plan for.
  - **Inflation and cost of living:** how distant shocks reach household prices, and how central banks and governments respond.
  - **Emerging-market exposure:** import-dependent economies (India in particular) bear shocks they do not cause.
  - **Energy transition:** the transition is incomplete, so oil dependence will persist for years and security of supply still shapes policy.
  - **Data availability:** real-time data (vessel tracking, high-frequency prices) now makes it possible to study empirically what could previously only be argued. This gives a "why now" that rests on data rather than on events.

**Paragraph 4: The practical question.**
- State, in general terms, the question that a policymaker, investor or planner would ask. For example: *when a major shipping route is disrupted, does it show up in oil prices, markets and consumer prices, and for whom?*
- Phrase it as an open question. Do not say what has or has not been answered.

**Paragraph 5 (optional, one sentence): The bridge.**
- "This report examines [that question] for [country/setting]." Nothing more. No roadmap.

### 1.2 How the introduction hands over to the rest of the report

| Chapter | Takes over from the introduction by asking… |
| --- | --- |
| Ch. 2 Literature review | *What is already known about this question?* The research gap emerges from the answer |
| Ch. 3 Research questions | *Given that gap, what exactly does this study ask?* |

So the flow is: **why it matters → what is known → the gap → what we ask.** The introduction never names what is missing, because the reader has not yet seen enough of the literature to agree.

### 1.3 What does NOT belong in the Introduction

- **No catalogue of events, dates, timelines or episode descriptions.** (Your draft's introduction listed individual disruptions with dates. That material is evidence, not motivation. Move event descriptions to the Data chapter, where the event catalogue lives.)
- No literature review and no research gap.
- No research questions, hypotheses, methods or results.
- No lists of numbers. One or two framing statistics are the maximum.
- No chapter roadmap ("Chapter 2 does…"). The table of contents does that job.

### 1.4 Quick self-check

- [ ] Does it fit on about one page?
- [ ] Could a non-specialist follow it?
- [ ] Does paragraph 3 name something concrete from today's world?
- [ ] Does it end on a question, not on a claim about the literature?
- [ ] Is every event, date and study mention gone?

---

## 3. Chapter 2 — Literature Review and Research Gap

**Purpose:** Show what is already known, and in doing so make the research gap visible. A reader who reaches the end of this chapter should be able to *predict* your research gap before you state it. The gap is the chapter's conclusion, not an assertion.

### 2.1 How the chapter works (the funnel)

The review is organised as a **funnel**: broad themes first, narrowing to the studies closest to yours. Every theme section follows the same four beats:

1. **What the theme is about** and why it is relevant to your question (1–2 sentences).
2. **What the key studies did and found** (cite them; describe their data, method and conclusion in one or two sentences each).
3. **What this literature does not do** (its limits, with respect to your question).
4. **A "so what for us" sentence** that carries the argument to the next theme.

Group studies by **theme**, never as a chronological list of papers. Compare studies with each other, not just one after another.

### 2.2 – 2.x Thematic sections **[To discuss]**

Suggested themes for this project, from broad to narrow. We can merge or drop some.


| Theme | What it should establish | What to emphasise as its limit |
| --- | --- | --- |
| A. Maritime chokepoints and physical oil flows | How disruptions and closures reshape routes, flows and network resilience | These studies stop at physical flows; they do not follow the shock into prices or the economy |
| B. Oil shocks, financial markets and the macroeconomy | How oil price movements relate to equities, exchange rates, gold and inflation; supply-driven versus demand-driven shocks | The source of the oil shock is usually treated as given (any oil-price movement counts) |
| C. India-specific evidence | How Indian equity, currency, gold and consumer prices relate to oil; the test batteries that earlier Indian studies used | Mixed findings; whole-sample methods; no link to identified, dated physical disruptions |
| D. Geopolitical events and market reactions | Event-study and structural-break evidence on how markets react to wars and sanctions | Typically one event, one country, or one market at a time |
| E. Cross-country and panel evidence | Differences between importers and exporters, and between advanced and emerging economies | Sets up the future panel work and shows what a single-country study cannot say |
| F. Methods literature (short, optional) | Why the tests you chose are standard for this question | Keep to 2–3 sentences, since details belong in Chapter 4 |


**Handling of non-academic sources.** Institutional reports and news analyses (for example, agencies' rapid assessments, energy-information statistics, consultancy briefs) are not peer-reviewed research. Do not present them as "literature". Use them for *background facts* (timing and scale of events) inside the Data chapter or an appendix, and say clearly that they are not statistical evidence. Your draft's "conflicts behind the disruptions" section is background of this kind and does not belong in the review.

**Considered and rejected.** Where you looked at a data source or method and rejected it, say so with the reason. This shows rigour.

**Do not include a literature matrix.** Compare the studies in the text; the gap must be clear from the prose.

### 2.last Research Gap

**Identify the gap from the literature review.** Every gap must follow from studies already reviewed in this chapter. Nothing new is introduced here.

- First, state in two or three sentences what the reviewed studies establish, theme by theme, with citations.
- Then write: "The literature reviewed here leaves [N] gaps."
- Give each gap a bold lead-in and show its derivation: **what the named studies do** (cite them and the theme section) → **what they leave uncovered** → **why it matters for this question**.
- Typical pattern for the gaps: (a) *the question asked in the literature differs from the useful question*; (b) *a link is assumed or tested only on average, not at identified events*; (c) *evidence covers one country or one market*.
- A gap may only be claimed if the review covers the work closest to it. If studies exist that partly fill it (for example, event studies of market reactions or cross-country studies), review them and state what remains.
- State only what a study's cited source supports. Hedge claims honestly: "No study reviewed here…" rather than "No study has…".
- Close with a short paragraph saying how this project positions itself relative to the closest study, and what it keeps from it and what it changes. Do not list research questions here; they come next.

**Points to settle together:**

1. How many gaps to claim (two or three sharp gaps beat five vague ones).
2. Which single paper is the "anchor" study that the project replicates or extends.
3. How wide the review should be (peer-reviewed only, or including working papers).
4. Whether the methods literature belongs here (short) or only in Chapter 4.

---

## 4. Chapter 3 — Research Questions

**Purpose:** State, as a separate and prominent chapter, exactly what the project asks, in response to the gaps. Write research questions, not objectives.

### 3.1 Research questions

- A numbered list of 3–5 questions, labelled RQ1, RQ2, …, each written as a question that ends with a question mark.
- Each question maps to one or more research gaps (say which) and, later, to one section of the Methodology and one of the Results.
- Phrase questions so they can be answered with evidence; avoid questions that presuppose a particular finding.
- State the scope in research terms: the questions this report addresses. Place later extensions in Chapter 9.

### 3.2 Hypotheses

- A table with columns: *ID · link tested (cause → outcome) · expected sign · note*. Fix the expected signs **before** estimation and say so.
- State the null and the alternative hypothesis once, in general terms, below the table.
- Say which research question each hypothesis serves.
- Keep to hypotheses you will actually test in this report.

### 3.3 Scope and contribution (short)

- One short paragraph on scope: the current study covers one country (India), with global benchmarks as reference; the cross-country panel is an extension (Chapter 9).
- Then a lettered list (a)–(d) of specific contributions, each with a section pointer, e.g. "(Section 6.4)". Be modest and specific, and separate what you built from what others produced (data and methods adopted from earlier studies).

---

## 5. Chapter 4 — Prerequisites for the Methodology

**Purpose:** The concepts a reader needs *before* the methodology makes sense. This chapter replaces the "Theoretical Framework". It is not a textbook: every item must be used later in the Methodology or Results. A reader should be able to follow Chapter 6 without looking anything up.

### The pattern for each concept

For each concept or test, use five short beats:

1. **The idea in plain words**: what question does it answer?
2. **The core formula or procedure** (numbered equation, symbols defined).
3. **The null hypothesis and the alternative hypothesis**, stated explicitly.
4. **How to read the output**: what a "significant" result does and does not tell you.
5. **Why it is used here**: one sentence linking to your data or research question.

### Proposed content **[To discuss]**

Your draft report goes straight into tests. This chapter would let a reader follow them. Here is what I would keep, add, remove and move.


| Action | Item | Reason |
| --- | --- | --- |
| **Keep (adapt)** | The "classical to adapted" idea: the standard textbook definition of the central concept, and why it needs adapting for your data | Only if you build a new measure (for example a disruption index). Otherwise drop |
| **Add** | **Stationarity and unit roots** (ADF, Phillips–Perron, KPSS, Zivot–Andrews): why prices are differenced and spreads used in levels | Every later test depends on it |
| **Add** | **Cointegration** (Johansen) and why its absence rules out an error-correction model | Explains a negative result in Chapter 7 |
| **Add** | **Predictive causality** (Granger, Toda–Yamamoto): what "Granger-causes" means and why it is not causation | Prevents over-reading |
| **Add** | **Event studies**: event window, estimation window, normal-return model, cumulative abnormal return, and the choice between parametric and empirical-percentile tests | The core of your event analysis |
| **Add** | **Structural-break and shift tests** (CUSUM, Chow, variance-ratio and Brown–Forsythe, ICSS, correlation-change tests) | One short paragraph per test, no more |
| **Add** | **Multiple-testing correction** (family-wise versus false-discovery rate; Benjamini–Hochberg) | Many tests are run, so this is essential for honest claims |
| **Add** | **Robust inference**: fat tails, volatility clustering, HAC standard errors | Justifies the choice of tests |
| **Add (short)** | **Panel-data preview**: fixed effects, clustered standard errors | One paragraph, to prepare the reader for Chapter 9 |
| **Add (optional)** | A one-page **"reading guide" table**: test → null hypothesis → alternative hypothesis | Very useful to a reader (and an examiner) |
| **Remove** | Worked numerical example of a composite score | Only keep if you introduce your own index |
| **Remove** | Weighting methods for composite indicators | Not needed unless you build a weighted index |
| **Move to Chapter 6** | Evaluation metrics, baselines, and the exact parameter values of each test | Values and procedures are methodology, not prerequisites |
| **Move to Chapter 5** | Background on the events themselves | That is data (the event catalogue) |


**Style rules:** number all key equations (1), (2), (3)…; refer to them by number later; define each symbol on first use; keep each concept to a quarter-page; when a concept is not used later, delete it.

---

## 6. Chapter 5 — Data

**Purpose:** Describe, dataset by dataset, exactly what data you use and where it comes from. A reader should be able to re-download every series from this chapter alone. Nothing here describes what you *do* to the data. That is Chapter 6.

### 5.1 Overview

- A short paragraph: all datasets, their general type (e.g. physical flow data, price data, macroeconomic data, compiled event data), and whether they are free and public.
- The **common sample period**, the binding constraint that sets it, and the frequency of each group of data.

### 5.2 Each dataset in detail (one subsection per dataset or dataset group)

For every dataset, in this order:

1. **What it measures** and why it is needed for which research question.
2. **Source and access**: the publisher, the exact series name or code, the URL or database path, and the access date.
3. **Construction**: how the provider produces it (for example, derived from vessel-tracking signals, an exchange-published index, a survey), and its known limitations.
4. **Frequency, coverage and units**: start and end dates, number of observations, units, number of entities (countries, ports, locations).
5. **Country or market** it represents (domestic, foreign, global).

**Oil prices in US dollars only.** India pays for crude in US dollars, so report and test Brent (and the other benchmarks) in dollars. Do not construct a rupee-denominated oil price. Study the rupee exchange rate as a separate outcome, and say in the Data chapter that the rupee cost of oil also depends on that rate.

Group the datasets logically (for example: *physical flows*; *oil benchmarks*; *financial markets*; *macroeconomic data*; *supply-chain pressure measures*). Put the grouped overview in **summary tables** (Table 1: series · source · frequency · country · use), and a **timeline figure** showing coverage of each series.

### 5.3 Compiled data (the event catalogue)

If any data was compiled by hand (such as a catalogue of events), describe it here as a dataset. This is a single-author study, so never attribute the compilation or any judgement to a "project team":

| Do not write | Write |
| --- | --- |
| "The project team compiled a catalogue of events from news reports." | "A catalogue of events was compiled from news reports." |
| "An event catalogue compiled by the project team" | "An event catalogue compiled for this study" |
| "The event dates are judgements by the project team." | "The event dates involve judgement and rest on news reports." |

- Where each entry comes from (the news or institutional sources).
- What fields it has (for example, news date, traffic date, type, shipping signature).
- The rule that the catalogue was **fixed before** any outcome series was tested.
- This is the right place for short descriptions of the events themselves, kept to what a reader needs to interpret the table.
- **Include an event only if it passes all three checks:** (a) a measured effect in the disruption data (a detected shift or spike, or a change that is rare compared with ordinary dates); (b) a news or institutional source confirming what happened and when; and (c) relevance to India, fixed in advance: the disruption is on a route that carries India's oil or trade, or it affects world oil supply. State the checks and show the evidence in a table. **Never select events by whether Indian markets reacted**: that would build the answer into the sample. Report the reactions, including the absent ones, in Results. If the catalogue is revised after outcomes have been tested, say so and rerun every event test.
- Do not include typhoons or other brief weather stoppages, and do not compare results with typhoon or other placebo events anywhere in the report.
- **Describe every event in the catalogue**, in date order, each with a cited source for what happened and when. Give each one the same fields (what happened, date, scale of the shipping effect). If an event had no measurable shipping effect, say so.

### 5.4 Provenance and honesty

- State whether the data is observed, estimated, or modelled, and what that means for reliability.
- Note properties of the data that affect interpretation (provisional or revised releases, changes of base year, estimated values).
- Do not mention series that were not obtained, download problems or files that are not used. Keep that list in your own working notes.

### 5.5 Data quality issues found

- List each problem found in the raw data (negative or impossible values, bad ticks, gaps, truncated series), with the **count** affected and the action taken.
- Keep the detail short. The *rule* used to detect and treat each problem belongs in Chapter 6.

### What moves out of the old "data" section

| Item | New home |
| --- | --- |
| Seasonality adjustment rules | Chapter 6 (preprocessing) |
| Calendar and time-zone alignment | Chapter 6 (look-ahead control) |
| Disruption index, rerouting share (constructed measures) | Chapter 6 |
| Descriptive statistics (mean, SD, skew, kurtosis) | Chapter 7 (results) |

**Style rules:** short subsections, one dataset each; source tables with exact series codes and URLs; no results or interpretation.

---

## 7. Chapter 6 — Methodology

**Purpose:** Explain, in reproducible detail, what you did to the data and how each research question is tested. Every procedure here uses concepts from Chapter 4 and data from Chapter 5, and every result in Chapter 7 must trace back to a procedure here.

### 6.1 Overview and pipeline

- One paragraph, plus a **flow diagram** from raw data → cleaning → transformations → constructed measures → tests → outputs, with the research question (RQ1, RQ2…) each branch serves.

### 6.2 Preprocessing

- Cleaning rules and thresholds used for the problems listed in Section 5.5 (state the detection rule and the treatment).
- Handling of missing values (for example, maximum forward-fill length).
- Transformations (log returns, spreads, levels) and the reason for each, linked to the stationarity checks of Chapter 4.
- State that **all estimation and testing use log returns**, and that return values are converted to percentages only for reporting (see "Reporting returns as percentages" in Section 8).
- **Seasonality**: how it was tested and the rule for adjusting only where significant (including the multiple-testing correction used).

### 6.3 Timing and look-ahead control

- Calendar alignment between markets in different time zones, and the rule that prevents a series from being matched to information it could not yet have reflected.
- Any other rule that stops future information from entering an estimate (for example, estimation windows that end before the event window starts).
- This section replaces "leakage control" from the machine-learning version of this guide.

### 6.4 Constructed measures

- Each measure you build (disruption index, rerouting share, price spreads; no rupee-denominated oil price): the definition as a numbered equation, the reason for the design (for example, direction-free, comparable across locations), and its properties.

### 6.5 Event definition

- How events enter the analysis: the two kinds of dates (e.g. news date and traffic date) and the reason for each.
- The rule for including events (Section 5.3). Apply every event test only to catalogue events. Measure false alarms on ordinary dates (Section 6.7), and do not report event tests on any comparison set (typhoons, placebo dates presented as events, or data-detected breaks outside the catalogue).

### 6.6 Analysis, research question by research question

One subsection per research question or test family, each with the same layout: *question → test(s) used → parameters → decision rule → output produced.*

- Identification of disruptions (detection method, thresholds, practical filters, correction).
- Whole-sample relations (unit roots, lag selection, cointegration, causality). Test cointegration both without and with allowance for structural breaks. Where dummies or searched break dates make the standard critical values invalid, obtain p-values by simulation and state the method.
- Event-by-event reactions (event study design, windows, normal-return model, significance tier).
- Shifts in level, variance and correlation around events.
- Any additional outcome (for example, consumer prices at monthly frequency, and why it is treated separately).

### 6.7 Significance rules and robustness design

- The multiple-testing correction, the level of significance and how many tests it covers.
- The decision rule **fixed before estimation**. If a rule was later changed because it performed poorly, say so here, state why, and report both versions.
- Sensitivity checks that were run.
- **Calibration of every test (the false-alarm check):** apply it to all ordinary (non-event) dates and report, in one table, how often each test rejects. If the rate is far above the nominal level (common with a few dozen monthly observations), judge significance against the non-event distribution, and say so if this rule was added after seeing results.

### 6.8 Implementation

- Language, libraries and tool stack.
- A **module table** (Table N): file or module → responsibility, one line each. Mention that every parameter sits in one configuration file (Appendix A).

**Style rules:** one idea per short section; exact parameter values; state the decision rule before showing results; bold key terms where they are first defined.

---

## 8. Chapter 7 — Results

**Purpose:** Report what has actually been found so far, and nothing else. This chapter is the one most at risk of over-claiming. Treat it as a ledger of evidence.

### Ground rules for the results chapter

1. **Report only what has been computed.** If a test has not been run, it does not appear in this chapter. Report every computed result that bears on a hypothesis, including those that are not significant: no cell should read "not reported".
2. **Every claim is backed by a table or figure**, and every table or figure is discussed. No number appears in the text alone.
3. **Describe, do not explain away.** Say what the data show. Offer a possible explanation only if you label it a hypothesis and say it has not been tested (your draft does this well: "one possible explanation, not tested here, is…").
4. **Never use causal language** for whole-sample statistical relations ("is associated with", "precedes", "is followed by" rather than "causes"). Event-based findings are "detectable at these events", not general elasticities.
5. **Report null and unexpected results with the same prominence as significant ones.** "No significant link" is a finding. A sign opposite to the expected sign is a finding.
6. **Say how much evidence stands behind a result**: number of events, number of tests, and whether it survived the multiple-testing correction and the ordinary-date check.
7. **Say which stage a result is in**, using consistent labels: *established* (survives the correction, using a test whose false-alarm rate is acceptable), *suggestive* (significant only under a looser tier or before correction), *not significant*.
8. **Do not extrapolate** beyond the sample or the countries covered.

### Suggested section sequence **[To discuss]**

| Section | Question answered | Typical content |
| --- | --- | --- |
| 7.1 Descriptive statistics | What do the data look like? | Statistics table (N, mean, SD, min, max, skewness, excess kurtosis); time-series figures; distribution diagnostics that justify later test choices (fat tails, volatility clustering) |
| 7.2 Identified disruptions (RQ1) | What disruptions do the data reveal, independently of the news? | Table of detected shifts and spikes with sizes and significance; figure of series with detected breaks; how each matches the event catalogue; items that match nothing |
| 7.3 Whole-sample relations | Do the hypothesised links appear on average? | Unit-root table; cointegration tables (without and with breaks); causality table. State clearly which links are and are not significant |
| 7.4 Event-by-event reactions (RQ2, RQ3) | Did markets react at identified events? | CAR table, event × series heat-map, summary of where evidence concentrates; comparison with ordinary dates |
| 7.5 Shifts in level, volatility and correlation | Did the *nature* of the relationships change? | Tables and figures for each type of shift; timing relative to events |
| 7.6 Other outcomes (for example, consumer prices) | Is there a response in slower-moving outcomes? | Consumer prices by group (headline, fuel and light, transport, core): causality table; shift tests with their calibration. State the sample period and the events covered |
| 7.7 Summary of findings | What has been found, and what has not? | **Evidence ledger**: a table with one row per hypothesis: expected sign · observed result · status label (from rule 7) · supporting table or figure. Then a short numbered list of the main findings |
| 7.8 Limitations | How far can the findings be trusted? | Numbered list, each with a bold label and 1–3 sentences: number of events, confounding events, proxies used, test power in short samples, rule changes, geographic coverage |

### The four beats for every results section

1. **Say what is measured** and point to the table or figure.
2. **Show the table or figure** (caption above tables, below figures).
3. **Interpret in plain words**, comparing with the reference value (the null, the ordinary-date rate, the expected sign).
4. **Note anomalies and caveats** that a sceptical reader would raise.

### Reporting returns as percentages

**Rule:** use log returns for all computations and tests. Whenever a return value is reported in the report, show it as a percentage, because it is easier to interpret.

**Formula:** percentage = 100 × (e^x − 1), where x is the log return or cumulative abnormal return (in code, `100 * np.expm1(x)`). Do not simply multiply by 100: a log return of +0.540 is **+71.6%**, not +54%.

| What is reported | How to present it |
| --- | --- |
| Daily or cumulative log return | Convert with the formula |
| Cumulative abnormal return (CAR) | Convert the final sum with the formula. Call it an **abnormal change**: the distance from the level the normal-return model expected, not the raw price change |
| Descriptive statistics: mean, minimum, maximum | Convert with the formula (the converted mean is the average compound daily return) |
| Descriptive statistics: standard deviation | Not a return value, so the formula does not apply. Report 100 × the standard deviation of log returns and label it as such |
| Skewness and kurtosis | Unchanged; state that they are computed on log returns |
| Charts with a return axis | Plot the converted values and label the axis "%" |
| Inflation computed as a log change | Convert with the formula |

**Leave unchanged:** spreads (in currency units), p-values and q-values, test statistics, variance ratios, correlations and shipping-traffic changes that are already percentages.

- Convert from unrounded results, then round to one decimal place.
- Say once, in the Methodology and in the relevant captions, that tests use log returns and reported returns are percentages.
- Never write "log points" next to a fraction such as 0.54.

### Writing rules

- Use **bold** for the best or significant values in tables, and define the markers (\*, †, bold) in the caption.
- Tables use horizontal rules only; figures have informative titles, labelled axes with units, and a caption readable on its own.
- Cross-refer backwards to the procedure in Chapter 6, and forwards to the limitation or Future Work item it motivates.
- Keep Chapter 7 free of recommendations, forecasts and policy advice.

---

## 9. Chapter 8 — Conclusions

**Purpose:** Close the study in about half a page.

- A numbered list, one conclusion per item, each restating a finding **with its key number** and tied to a research question (answer every research question, within the stated scope).
- Include the honest limits (what is established, what is suggestive, what is unknown).
- No new results and no new claims.
- End with one sentence pointing to Chapter 9.

---

## 10. Chapter 9 — Future Work

**Purpose:** Set out the research programme that follows from the findings, written as a research plan and not as a task list. The main extension is from a single country (India) to a **panel of several countries**.

### 9.1 Extensions of the current study **[To discuss]**

Research extensions that follow from the limitations in Section 7.8. Phrase each as a question to be tested, not as a missing item:

- **Further transmission links** (for example, wholesale fuel inflation, short-term interest rates and daily non-fuel prices): state the hypothesis, the expected sign and the test.
- **More events and non-event dates**, to raise the power of the event tests and of their calibration.
- **Robustness** to event windows, normal-return models and detection thresholds.
- **Competing explanations** raised in Chapter 7 (for example, freight and insurance cost against war-risk premium).

### 9.2 Cross-country panel regression **[To discuss]**

The long-term plan is to repeat the analysis for several countries and estimate a panel regression. Points I would include:

**Why a panel.** Six events and one country can show that an effect is *detectable*, not how large it is in general or what makes some countries more exposed. A panel adds variation across countries and time, and lets you test *why* responses differ.

**Possible design.**

- **Unit and frequency:** country × day or country × week (country × month for consumer prices).
- **Outcomes:** the same family of outcomes for each country (equity index, exchange rate, consumer price inflation, fuel prices), with oil benchmarks in US dollars.
- **Key explanatory variable:** a **country-specific exposure to disruption**, such as the disruption measure at each chokepoint weighted by the share of that country's crude imports (or energy imports) passing through it, built from bilateral trade data. This gives variation across countries, which a global shock alone cannot.
- **Specification:** a panel event-study or distributed-lag model, or local projections for impulse responses, with **country fixed effects** and **time fixed effects** (time fixed effects absorb the common global shock, so identification comes from differential exposure).
- **Inference:** standard errors clustered by country, with attention to the small number of clusters; the multiple-testing logic of this report carried over.
- **Panel diagnostics:** panel unit-root tests (for example IPS, Pesaran CIPS), cross-sectional dependence tests, and panel causality or cointegration tests if levels are used.
- **Heterogeneity:** importers versus exporters; share of oil in the import bill; exchange-rate regime; whether retail fuel prices are administered or market-set (this matters for pass-through to inflation); financial-market depth.

**Data needs.** Harmonised daily market data (equity indices, exchange rates) and monthly consumer prices for each country; bilateral crude trade by route for exposure weights; retail fuel prices where available; a list of countries with sufficient and comparable coverage.

**Known challenges to plan for.** Few distinct events, so event-specific effects are hard to separate from each other; confounding between events and wider wars or sanctions; differences in market hours and time zones; missing or low-quality data for smaller economies; the risk of treating exposure weights as exogenous.

### 9.3 Longer-term directions

- **Mechanism analysis:** separate the freight-cost, insurance, supply-risk and expectation channels using shipping-cost indices, insurance data or news-based risk indices.
- **Volatility modelling:** conditional-volatility models around events, to measure how long elevated risk persists.
- **Pass-through to prices:** a fuller model for retail fuel and consumer prices where administered prices matter.
- **Other commodities and routes:** the same framework for gas, grain or container trade.
- **Real-time monitoring:** using the disruption measure as an early-warning indicator.

**Rules for this chapter:** every item links back to a finding or a stated limitation; write it as research design; no status labels, download tasks or software notes; do not present future work as if it were a result.

---

## 11. References

- Numbered, in order of first citation, matching the in-text citations [1], [2]…
- Use a consistent technical style (IEEE-like): authors, title, venue or publisher, volume/number, pages, year, DOI or URL.
- Mix of sources: foundational studies, recent peer-reviewed papers, the anchor study, data-provider documentation, and (clearly distinguished) institutional reports.
- About 20–30 references is adequate; every one must be cited in the text.

---

## 12. Appendices

**Purpose:** Hold detail that would interrupt the flow of the main text but is needed for reproducibility.


| Appendix                       | Content                                                                                                             | Format                                    |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------- | ----------------------------------------- |
| **A: Configuration**           | Every parameter that affects a result, grouped (cleaning, windows, thresholds, significance rules). Name the config file. | One table: *Group \| Parameter \| Value*  |
| **B: Series catalogue and event details** | Full list of series codes and URLs, and any extended event detail not needed in the main text.         | Tables                                    |
| **C: Supplementary results**   | Secondary tables and figures referred to from Chapter 7 but not essential to the argument.                         | Tables and figures with captions          |


Each appendix is introduced by one sentence and then goes straight to the table.

---

## 13. Writing Style

The report is written in two styles at once. **Expository academic style** governs how claims are worded. **Technical / scientific report style** governs how sentences and pages are built. When the two seem to pull apart, use the rule in 13.3.

### 13.1 Expository academic style (how claims are worded)

**Purpose:** Explain facts, evidence and logical relationships. Do not persuade and do not give personal opinion.

- **Objective, third-person prose.** The subject of a sentence is the data, the test, the study or the result, never "I" or "we think". Write "the analysis finds…", "the test does not reject…", not "I believe…".
- **Hedged language that matches the strength of the evidence.** Use "the data suggest", "is consistent with", "is associated with", "indicates", "there is evidence that". Avoid "proves", "shows conclusively", "clearly demonstrates", "obviously".
- **Scale the hedge to the evidence.** A result that survives the multiple-testing correction and the ordinary-date check can be stated plainly ("Brent rose significantly at this event"). A result that holds only under a looser test is "suggestive". An untested explanation is introduced as "a possible explanation, not tested here, is…".
- **No persuasion and no value words.** Remove "importantly", "remarkably", "dramatic", "fortunately", "crucial". Let the number carry the weight.
- **Causal language is reserved for designs that support it.** For whole-sample statistical relations use "precedes", "is followed by", "predicts", not "causes" or "drives".
- **Logical relationships are made explicit.** Use connectives that state the relation: "because", "therefore", "in contrast", "by comparison", "as a result", "however". One paragraph carries one point, and the first sentence states it.
- **Evidence before interpretation.** State the result with its number, then the interpretation, then the caveat.
- **Define, then use.** Every technical term and abbreviation is defined at first use, and used with the same meaning thereafter.
- **Attribute.** Every fact from outside the study carries a citation. Distinguish what a source found from what the study found.

| Instead of | Write |
| --- | --- |
| This proves that oil drives the rupee. | The results suggest that the rupee weakened after the oil price rise. |
| I think the effect is large. | The abnormal change in the price is +71.6% (Table 11). |
| Clearly, the disruption caused the rise. | The rise followed the disruption within five trading days. The design does not isolate cause. |
| Remarkably, gold fell. | Gold ended 14.7% below the level expected by the market model, opposite to the expected sign. |

### 13.2 Technical / scientific report style (how sentences and pages are built)

**Purpose:** Clarity and speed of reading. A reader should be able to scan the page and find the answer.

- **Concise, active-voice sentences.** Aim for roughly 15–25 words. One idea per sentence. Write "The test detects 23 shifts", not "23 shifts are detected by the test", where the active form is clear. (The subject is still impersonal: the test, the analysis, the procedure.)
- **Imperative statements for procedures.** In the Methodology and in any step-by-step description, give steps as short commands or direct statements: "Divide each count by its seasonal factor." "Remove returns above six robust standard deviations."
- **Scannable formatting.**
  - **Tables** for anything that compares items: datasets, parameters, hypotheses, results, ledger of findings.
  - **Numbered lists** for ordered steps and for research questions.
  - **Bulleted lists** for parallel items, with a bold lead-in phrase.
  - **Descriptive subheadings** that state the content ("Seasonality is adjusted only where significant"), not vague labels ("Further analysis").
- **Lead with the answer.** Give the finding or the decision first and the detail after.
- **Precision.** Give exact values, units, counts, sample sizes and dates. Use the same unit and decimal places within a table.
- **Plain vocabulary.** Prefer "use" to "utilise", "show" to "demonstrate", "about" to "approximately", unless precision needs the longer word.
- **No filler.** Delete "it is worth noting that", "it should be mentioned", "in order to".
- **Every table and figure stands alone.** The caption says what is shown, the sample, and what the markers mean.

### 13.3 How the two styles combine

| Part of the report | Lean toward | Notes |
| --- | --- | --- |
| Introduction, Literature review | Expository academic | Flowing, third-person paragraphs; hedged claims about what studies found and did not find |
| Research questions | Technical | Numbered questions; hypotheses in a table |
| Prerequisites | Both | Plain explanation first (expository), then formula, null and alternative hypotheses and reading guide in a fixed, scannable layout |
| Data | Technical | Tables, series codes, URLs; short descriptive paragraphs |
| Methodology | Technical | Imperative steps, numbered lists, parameter tables, flow diagram |
| Results | Both | Technical layout (tables, bold lead-ins) with expository wording of every finding (hedged, no causal claims) |
| Conclusions, Future work | Both | Numbered items; hedged statements; no new results |

**Rule when the two conflict:** keep the technical structure (short sentences, lists, tables) and the academic wording (objective subject, hedged verb). For example, "The CUSUM test detects 23 mean shifts (q < 0.01)" is active, concise and objective. "The data suggest that the rupee weakened after the event" is hedged and objective, and still short.

### 13.4 Instruction block for an AI writing assistant

Copy this block into the prompt when using an AI tool to draft or edit any section:

> Write in two combined styles. First, expository academic style: objective, third-person prose; no first person, no persuasion, no personal opinion; use hedged language that matches the strength of the evidence ("the data suggest", "is consistent with", "is associated with"), and never "proves" or "clearly shows"; do not use causal wording for statistical associations. Second, technical report style: concise active-voice sentences with an impersonal subject (the test, the analysis, the study); imperative statements for procedures; scannable formatting with tables, numbered lists and descriptive subheadings; lead with the finding; give exact numbers and units; remove filler and value words. Report only results that have been computed, and label null and unexpected results as clearly as significant ones. The report has a single author: never mention a project team or partner. Write no project-status notes (missing data, pending sections, download problems, "not reported"), and never call the report interim or the project incomplete. Use log returns in all tests, and report every return value as a percentage, 100 × (e^x − 1). Write the abstract as a short overview that names the method and contains no numbers. Report oil prices in US dollars only. Write research questions, not objectives. State a null and an alternative hypothesis for every test. Do not include a literature matrix or any typhoon or placebo comparison.

---

## 14. Cross-Cutting Writing Conventions

1. **Numbering:** chapters (1, 2…), sections (1.1), subsections (1.1.1); tables, figures and equations numbered continuously across the whole report.
2. **Cross-referencing:** refer to every table, figure and equation by number *before* it appears. Use forward and backward pointers ("Section 6.4", "Equation (3)") liberally. This makes the report read as one argument.
3. **Voice:** impersonal; past tense for what was done, present tense for what is true. Avoid "I think". Use "this study" and "the analysis". The report has a single author: do not mention a project team, a project partner or any group of authors, anywhere in the report. See Section 13 for the full style rules.
4. **Section size:** most sections are 1–3 short paragraphs. If a section grows long, split it.
5. **Lead with the claim:** each paragraph's first sentence states its point; the rest supports it.
6. **Precision:** exact numbers, parameter values, counts and sample sizes; state units and the sample period.
7. **Honesty devices:** "reported even where unflattering", "not significant", "suggestive", "a possible explanation". These are the signature of a trustworthy report.
8. **Emphasis:** bold only for first-time key terms, list lead-ins and significant values in tables; italics for variable names and cautions.
9. **Visual style:** clean tables with horizontal rules, a consistent colour palette, figures with informative titles and captions that can be read standalone.
10. **Separation of roles:** Data says what it is, Methodology says what was done, Results says what was found, Future Work says what is next. Do not mix them.
11. **Consistency check before submission:** numbers in Results = Conclusions, and the Abstract contains none; every symbol and abbreviation used is defined; every reference is cited; every table and figure is referred to; every research question is answered within the stated scope.

---

### No project-status notes in the report

An academic report states what the study does and finds. It does not describe the state of the project.

| Do not write | Do instead |
| --- | --- |
| "This interim report", "results to date", "the next phase" | "This report", "results", "an extension" |
| "These events cannot yet be tested." | State the sample period the test covers |
| "Several series are still missing." | Leave it out; keep the data list in working notes |
| "This section is pending." | Leave the section out until it is written |
| "The site was unreachable / needs a manual download." | Name only the source actually used |
| "Not reported." | Report the computed result |

Scientific limitations (few events, confounding, proxies, coverage, rule changes) still belong in Section 7.8.

---

## 15. Quick Checklist for Your Own Report

- [ ] Front matter: title page, declaration, certificate, acknowledgements, contents, symbols list, abstract (short overview with the method; no numbers)
- [ ] Ch. 1 Introduction: motivation only, with a link to a current-world issue. No event lists, no gap, no research questions, no roadmap
- [ ] Ch. 2 Literature review: themed funnel → research gap (2–3 gaps) identified from the reviewed studies at the end; no literature matrix
- [ ] Ch. 3 Research questions: numbered questions (RQ) mapped to gaps → hypotheses table with expected signs fixed in advance → scope and contributions
- [ ] Ch. 4 Prerequisites: stationarity, cointegration, causality, event studies, shift tests, multiple testing, robust inference, panel preview, reading-guide table with null and alternative hypotheses
- [ ] Ch. 5 Data: overview → one subsection per dataset (source, series code, URL, frequency, coverage) → compiled data and event catalogue → provenance → data-quality issues
- [ ] Ch. 6 Methodology: pipeline → preprocessing → timing and look-ahead control → constructed measures → event definition → analysis by research question → significance rules and robustness → implementation
- [ ] Ch. 7 Results: descriptive statistics → identified disruptions → whole-sample relations → event reactions → shifts → other outcomes → evidence ledger → limitations (only what has been computed)
- [ ] Ch. 8 Conclusions: numbered, tied to research questions, no new results
- [ ] Oil prices in US dollars only; no typhoon or placebo comparison anywhere
- [ ] Ch. 9 Future work: extensions of the current study → cross-country panel regression plan → longer-term directions
- [ ] No project-status notes anywhere (missing data, pending sections, download problems, "not reported")
- [ ] Single author: no mention of a project team or partner, on the title page or in the text
- [ ] References and Appendices (A configuration, B series and event details, C supplementary results)
- [ ] Style pass: objective third-person wording, hedged claims, no causal language for associations, concise active sentences, tables and lists where they help scanning
- [ ] Returns: tests use log returns; every reported return value is a percentage, 100 × (e^x − 1)
- [ ] Final consistency pass on numbers, symbols, references and cross-references
