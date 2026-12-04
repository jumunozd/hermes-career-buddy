# Writer method pack: CV, cover letter, selection criteria

Distilled 2026-11-14 from the Job Application Engine: `rules/cv.md`, `rules/cover-letter.md`,
`rules/template.md`, `voice/precedence.md`, `FEEDBACK_2026-10-21_taswater.md` (the user's instructions)
and `AGENTS.md`. This replaces reading those files one by one. If a rule here and the Engine ever
disagree, the Engine wins and this pack must be refreshed (`knowledge/SOURCES.md`).
Facts are NOT here: they are in `facts-digest.md` (generated). Never write a fact that is not there.

## 0. Hard rules (verify.py / fit.py enforce most of them)
- Name "The user", never accented. Zero em dashes anywhere. Australian English
  (organise, standardised, recognised, licence noun, programme, centre).
- Never invent a figure, date or title; never round or "improve" one. Missing -> Missing Fact Request.
- Approximate figures carry "approximately" or "around". Every percentage carries its base in the
  same sentence. Never add overlapping groups (Panorama training: ~15 trained, ~5 on the system).
- No first person in CV bullets (letter: yes). No empty adjectives or self-labels: magnitudes persuade.
- De-inflation: every noun phrase must survive "what exactly was it?".
- Titles, dates and fixed phrases come only from `facts-digest.md` roles; never a title the user did not hold.
- Prohibited patterns and attribution rules: see `facts-digest.md` §Prohibitions. They block delivery.
- CV max 2 pages, letter max 1 page, selection criteria statement max 2 pages: enforced by code.

## 1. Pasada 1: analysis and selection (nothing is drafted before this exists)
1. Classify the employer -> voice sector (`voice.md`): government/GBE/council/utility/critical
   infrastructure/health/education -> government voice; private/tech/consulting/mining -> private voice.
2. Keyword table, 15-25 rows, LITERAL words of the ad (never paraphrased). Source weight, high to low:
   job title and selection criteria > PD duties > terms repeated 3+ times > desirables.
   Clusters: domain, process, risk/reliability, stakeholder, behavioural. It lives in `targets.yaml` `keywords`.
3. Match Depth per keyword:
   | Depth | Meaning | Use |
   |---|---|---|
   | Direct | same or very similar work | may open the CV; written as direct |
   | Transferable | similar work, other context | always with its context; NEVER written as Direct |
   | Adjacent | exposure, coursework, certification | one line, Skills or Certifications |
   | Gap | no defensible evidence | out of the CV; letter only, once |
4. Write `targets.yaml` (`schemas.md`): ad -> capability tags with weight 1-3; then
   `bin/hcb engine select --folder <v>`. Draft ONLY from IN units of `selection.json`. A tie (EMPATE)
   is resolved with `prefer`/`exclude` plus a written reason. To use an OUT unit, add it to `prefer`.
   **University and dLab projects (the user, 2026-11-26).** Academic units never enter on score alone
   (academic cap 0). Read the `project_*` cards in the facts digest (objective, methodology,
   individual_contribution, results, `select_when`, `units`): when the ad matches a card's `select_when`,
   put 1-3 of that card's units in `prefer` with the reason, and present them as ONE entry in PROJECTS
   (`name` from the card; `tag` and `dates` from the card's `display_tag` and `display_dates`, e.g.
   "University project, assessed and approved by Engineers Australia", "Aug 2024"; dLab: "dLab innovation
   programme, UDD", 2018). Relevance is the only rule: include a project ONLY when it is relevant to the
   position (record the reason in `selection_reason`); no quota, and none at all when no card fits. Write the
   contribution only as the card's `individual_contribution` allows (dLab: "as the team's engineer
   responsible for the technical and financial work"); external figures stay "cited in the study". Engineers Australia narratives are the
   source: the card may say "assessed by Engineers Australia" only together with the skills assessment.
5. **Transversal pattern** (The user, 2026-10-21): find the ad sentence describing the ideal candidate;
   if a pattern repeats across several roles in the facts, it goes in the capability line, the first
   Summary sentence and the letter thesis. Count roles honestly ("in three different businesses").
6. **Sales thesis** (Chile first):
   a. For each essential criterion, look for evidence FIRST in `block: origin` roles (Chile).
   b. For each `block: australia` role: one line naming the ad skill it proves; that skill titles its bullets.
   c. One sentence: "<role and scope in Chile> plus <transferable skills proven in Australia> fit
      <ad role> because <main criterion>." Summary and letter thesis are written from it.
   d. Gaps: criterion with no evidence anywhere = gap (keyword status `gap`, internal only); in the letter it
      becomes at most one learning sentence, §5 "Missing requirements"; never a list.
7. Professional Title branch (§3) and why. 8. All questions for the user together, in one message (to the PM).
9. **Central words and role-implied duties (P-17, the user 2026-12-04).** Count the ad: a term used 2+ times or
   asked in a screening question is weight 3, and a weight-3 keyword must be literal in the CV or the letter,
   or a `gap` with reason. Then, for each recent role, list the duties its title normally implies that the ad
   wants (supervisor -> customer service, complaints, rosters; coordinator -> scheduling, records; store
   manager -> stock, suppliers, cash; site worker -> procedures, safety). If the facts hold none of them, ask
   the user (missing-fact request, `question_type: yes_no`, at most 5 per package, most central first). A weak
   synonym never stands in for a central word: "validating demand with customers" is not customer service.
   Case: Assemble Anything v2 (SOP x3, customer service in requirements and screening) passed every check with
   neither word in the CV; one minute of questions gave the facts.

Ad vs Position Description: the ad is the main grid; the PD gives literal vocabulary and "Challenges"
for the letter's role-understanding paragraph. Record the PD date; if older and different, assess
against the ad and note the difference.

## 2. Keywords and synonyms (The user, 2026-10-26: using the ad's keywords is a priority)
A synonym of a fact is allowed to match the ad's keyword if ALL hold:
1. It names the same thing that happened, same scope.
2. It does not raise title, seniority, ownership (initiated -> built), frequency (on request -> monthly),
   scale or formality (signed log -> audit programme).
3. It is not a tool (Power BI, SQL, SAP...: only if literal in the facts; `kind: tool`).
4. It does not touch a job title. 5. It is not in the prohibitions / `never_with`.
Register each one in `targets.yaml` with `synonym_of` = literal wording from the facts. Keywords with
evidence go to the CV with the ad's word; soft skills are `demonstrated` (proved, never labelled);
`gap`/`excluded` always carry a reason. Highlight `**keyword**` only for status `cv`, max 2 per bullet.

## 3. Professional Title (parametrised: config `cv.title_rule`, checked by `hcb style`)
Decide ONE thing and write it in targets.yaml: `engineering_required: true|false` + `professional_title_reason`.
True when the ad asks for an engineering degree, an Engineer/Analyst/Project Engineer title, or technical
analysis. Then:
- `true` -> `professional_title_branch: credential-led`; header line 2 = `professional_identity`
  ("Industrial Engineer"); capability line = 3-4 specialities (e.g. Project Engineering | Reliability |
  Process Improvement | Process Automation): industrial engineering first, AI never the headline
  (`identity.positioning_principle`).
- `false` (Officer, Coordinator, Administrator, Assistant, Technician) -> `capability-led`; header line 2 in
  the role's own vocabulary (e.g. "Project Documentation and Administration"), so he does not look
  overqualified; the Summary's FIRST sentence names the background ("... with an Industrial Engineering
  background ..."). The degree is never hidden (the user, 2026-11-25).
The page 2 running header and footer repeat header line 2.

## 3b. Selected Projects (the user, 2026-11-26)
- **Placement (the user, 2026-11-30): projects that help with THIS role go before Experience.** Section heading
  "Selected Projects" (`projects_heading` default). When at least one project supports a key requirement of the ad,
  `projects_position: before_experience`: the section sits after Skills, before Professional Experience, with only
  the projects that help this role, most relevant first. When none does (typically `ai_emphasis: low`), keep
  `after_experience` with the Hermes floor line and, unless the level is `low`, say why in targets.yaml
  `projects_position_reason` (`hcb style` fails a relevant-project CV with projects after Experience and no reason).
  Inside Experience, Chile still comes first; fit.py moves bullets to page 2 as needed.
- Content, chosen by relevance to the vacancy: Hermes Career Buddy is always there (a real, working project;
  name `project_name_display`, tag `project_tag_display`, rule 14); engineering projects (`project_*` cards: plant design, REP law, solar
  trees, dLab NOBI) only when relevant (§2 step 4). One entry per project, one line each, at most 25 words like any bullet (fit.py fails more, 2026-11-30).
- Business achievements stay in PROFESSIONAL EXPERIENCE under their employer: never move a result from any
  employer role into Selected Projects. fit.py fails a project that cites employer evidence.
- Positioning: Industrial Engineer empowered by AI, not an AI Developer. Hermes reads as process automation
  that saves time and keeps a human in control, never as model or software development.
- **Problem first (the user, 2026-11-28).** Every project line, letter paragraph and STAR case about a project goes:
  operational problem → solution → business value → measurable outcome; technical implementation last, and only
  when the role needs it. Hermes is a case study in Operational Process Improvement through AI: start from its
  `problem` field, then "Designed and implemented ...", then the metrics exactly as written. **In the CV, Hermes uses
  its approved display fields exactly (the user, 2026-11-30): name "Hermes | AI-Enabled Process Improvement System",
  tag "Independent Project", line `project_line_display`** ("Redesigned a repetitive administrative workflow with
  standardised processes, centralised data and human-supervised AI automation, cutting estimated manual time by 74%,
  over 10 hours per week."). `hcb style` fails any change; bold marks are allowed.

## 3c. AI emphasis by role (the user, 2026-11-28; `identity.career_direction`)
Set in targets.yaml `ai_emphasis` and `ai_emphasis_reason` (one line quoting the ad):
- `high`: the ad asks for automation, digital transformation, systems, data or AI. AI as a capability term in the
  digital Skills line ("AI-enabled process automation (human oversight)"), the Summary may name AI-enabled process
  improvement, Hermes leads Selected Projects.
- `medium` (default when unsure): improvement, analysis, project or planning roles. One AI capability term in Skills
  if the budget allows; at most one Summary clause on automation.
- `low`: site, operations, production or trades-adjacent roles. Only the floor: the Hermes line in Selected Projects
  and the AI credentials. No AI in the Summary, no AI term anywhere in Skills (`hcb style` fails it).
The level changes prominence, never facts or the always_include floor.

## 3d. What to lead with, by industry (the user, 2026-11-30)
Same identity everywhere (Industrial Engineer; AI an enabler; operational improvement the outcome), different
emphasis. Use the employer's sector (`config/employers.yaml` `sector`, or the ad) to choose which evidence leads the
Summary's second sentence, the first Skills line, the projects placed first and the letter's arguments. The ad's
requirements always win over this table; it never changes facts, the score or `ai_emphasis` rules.

| Sector | Lead with |
|---|---|
| mining, manufacturing, construction materials | process improvement, engineering project support, project engineering, site safety discipline |
| energy_utilities, renewables | operational improvement, asset management and data, project delivery |
| government, councils | business analysis, business improvement, project support, stakeholder communication |
| corporate services, finance, healthcare and large organisations | business process analysis, business systems, reporting people can act on |
| consultancy, automation | operational transformation, AI-enabled process automation (human oversight), problem-first projects |
| food_manufacturing, food_aquaculture | process improvement, production and operations support, quality and documentation |
| logistics | operations and supply chain analysis, costing, process improvement |
| infrastructure, civil_construction, construction | project support and controls, coordination, documentation, asset information |

## 4a. Style v3 (the user, 2026-11-25, after comparing with his Engineer 2026 CV): overrides 4 where they differ
- Fill two pages: `bullet_budget: 14` in targets.yaml (fit.py v2 default); the page break is placed by fit.py
  automatically (do not set `page_break_before`). Never pad: more evidence units, not longer bullets.
- Experience under thematic headings, from facts (`experience_order.default_headings`): Selected Project &
  Improvement Experience (origin), Australian Site & Operations Experience, Additional International
  Experience. Leave `experience_headings` and each role `context` unset: the renderer fills them from facts.
- Numbers first: prefer units with magnitudes (e.g. `ecyt_keepa_buildvsbuy` + `ecyt_keepa_operating_cost`:
  A$10,000 saved, A$300 to A$75 monthly). A derived percentage always carries its base in the same
  sentence (D-P9-4), e.g. "about 96% (from around 120 to 5 minutes)". Never repeat "approximately" in one
  bullet; never reuse the Summary sentence word for word in a bullet.
- Reductions read as percentages first, in the CV AND the letter (the user, 2026-11-25): "cut monthly server
  costs by 75% (from A$300 to A$75)", never only "from A$300 to A$75". `hcb style` fails a reduction without its %.
- Contact line 2 = `identity.contact_line_2_display` exactly ("FULL RIGHT TO WORK (SUBCLASS 491)", nothing else; the user 2026-11-25), every CV.
- Education: the degree line may add "Coursework included ..." naming verified academic units (plant layout,
  capacity and mass balance, project evaluation, BPMN in Bizagi), each cited in the claim map.
- Certifications: every credential marked `always_include`, names copied literally (checked); add other
  relevant ones while page 2 has room.
- Skills (the user, 2026-11-30, replaces the "AI tools" group): lines named by engineering capability, worded from
  the ad (model: "Process & Operational Improvement: Business process analysis | Process mapping (BPMN, UML) |
  Process standardisation | Continuous improvement"; "Project & Systems Management: Project management | Systems
  integration | Stakeholder communication | Staff training"; "Data & Digital Capabilities: Data analysis | Excel |
  Power BI | AI-enabled process automation (human oversight)"). Methods and business tools go in brackets after the
  capability they support, literal in facts. Never AI products (Claude, Claude Code, Hermes Agent, ChatGPT, Codex):
  they are tools, not competencies; they show in Selected Projects and Certifications (`hcb style` fails them).

## 4. CV structure and budgets (the 7-second rule; 11 bullets is the reference CV)
Order (fixed): header, contact band, PROFESSIONAL SUMMARY, SKILLS, [SELECTED PROJECTS when they help this role,
§3b], PROFESSIONAL EXPERIENCE (page 1);
experience continued, EDUCATION, CERTIFICATION (page 2). REFEREES only if the ad/portal asks.
| Element | Budget | Enforced by |
|---|---|---|
| Summary | max 55 words, 3 lines | fit.py (fails) |
| Skills | 3 lines, max 4 terms each, " \| " separated, NAMES ONLY | fit.py (fails) |
| Bullet | 15-25 words | fit.py (fails > 25, warns < 15) |
| Bullets total | max 12 | fit.py (trims by relevance) |
| Bullets per role | Chile 4, Australia 2, other international 1, concurrent 0 | select_evidence.py |
- Header: name, location (+ "willing to relocate to <city>" when relevant), phone, email, working rights,
  driver licence only if the role involves travel/field work. Values in `facts-digest.md` §Identity.
- Summary formula (2026-11-28, from recruiter feedback; overrides the older formula): (1) "Industrial Engineer with
  experience in <3-4 capability areas from the ad> across <sectors, e.g. logistics, retail and Australian site
  operations>": breadth first, never a single employer or country in this sentence (`hcb style` fails it);
  (2) what he does, in the ad's verbs ("identifying inefficiencies, translating operational needs into practical
  solutions, supporting implementation through testing, reporting and staff training"); (3) AI-enabled automation per
  `ai_emphasis` (none at `low`); (4) the credential when engineering matters ("Engineers Australia skills assessment
  completed"). At most ONE number, only the strongest proof for this role (`hcb style` fails more); results live in
  the bullets. No learning-target sentence.
  **Employer (2026-11-29, Writer rule 13 restored):** after the breadth-first sentence, one sentence names the
  employer the work is for, in natural wording, and connects his evidenced contribution to THIS role. With an agency,
  name the client and, if it reads well, the agency, never implying he works for either: "Brings ... to Chandler
  Macleod's Business Analyst Specialist assignment at Rio Tinto Bell Bay." Facts about the company only from the ad
  or `research.json`; no generic praise. `targets.yaml` `employer` / `agency` (`hcb style` fails a Summary that
  does not name `employer`; `employer: undisclosed` when the ad hides it, and flag it to the PM).
- Skills: every term must have a backing bullet in Experience or Selected Projects; never repeat evidence sentences there;
  never learning targets.
- Experience: ONE heading. Blocks: Chile (`origin`) first, then Australia, then other international in
  one compact line. Inside a block: most relevant first, ties reverse-chronological. Country on each role
  line. Concurrent part-time roles nest under the main role ("Concurrent, part time"), no own dates.
  Result in the first words of a bullet; evidence closes the same bullet; low-relevance periods compress
  to one line. Context lines never self-diminishing ("currently working operationally on days off" is banned).
- Bullet shape: at most 4 of 6 bullets with `**Headline:** verb-result-method-evidence`; at least 2 in
  plain prose; no two bullets open the same way. Headlines name the concrete thing ("Build versus buy"),
  not a category ("Cost Reduction").
- The most relevant role must be on page 1 or opening page 2. The first Australian role usually carries
  `page_break_before: true`. No role block splits across pages.
- Hiding dates or the current job is never allowed: order changes framing, not facts.

## 5. Cover letter (proves fit; the CV proves capability). Rewritten 2026-11-28 from recruiter feedback
**Write as the specialist the employer is hiring, never as someone looking for a chance to learn** (the user,
2026-11-28, AP-3fde3dcb5320a81867abb7b1). **Built from the ad (2026-11-29, corrects the fixed 250-300 words / three
arguments):** list the ad's key requirements and keywords first, then pick verified evidence for each and write as
many arguments as they need. Hard limit: ONE legible page (fit.py fails more; fonts and margins are fixed, never
squeezed), unless the ad asks otherwise. Length is never a goal: each paragraph must add evidence or a clear link to
the role, or it goes; around 280-380 words is usual, and over ~380 `hcb naturalness` warns so you re-check every
paragraph. First sentence short, no sentence over ~30 words. Structure:
1. **Thesis** (2 sentences): what he is, in the role's terms, and the specific value he brings to THIS role.
2. **Two to four arguments**, one paragraph each, taken from the ad's most important needs (not every criterion):
   each opens with a claim in the ad's words, then the evidence that proves it, with its context (where, what was
   wrong, what he did) and magnitudes. Keep the useful context and examples; cut only what proves nothing for this
   ad. Example set for an analyst role: identifying and improving processes; connecting operational needs with
   technical solutions; implementing systems and supporting people on site; reporting people can act on. The AI line
   (Hermes, per `ai_emphasis`) is ONE sentence inside the argument it supports, never its own paragraph. Academic
   projects only when an argument needs them. Keywords appear where the evidence is, never repeated to score.
3. **Close** (2 sentences): the contribution he would make to the employer's operation ("I would welcome the
   opportunity to support practical improvements across <site>'s operational processes, systems and reporting."),
   location as "Based in Tasmania" (never the town), brief thanks.
Never: a paragraph that explains what the role needs or restates the ad ("The role needs...", "This position
requires..."): understanding shows in the evidence chosen. Never personal development aims in a document ("build
Australian experience", "develop my direction", "learn your approach", "opportunity to grow"): career direction
(`identity.career_direction`) only steers what to emphasise. Chile and Australia appear where the evidence is, not
in a fixed order. Numbers follow the CV rules.
- **Missing requirements: a foundation, never a deficit and never "ready to learn" (2026-11-28).** Never list what
  is missing, apologise or compare down ("not equivalent", "remain gaps", "I lack", "no experience in"). If an
  essential requirement has no direct evidence, at most ONE sentence inside the matching argument that bridges from
  the closest real experience: "My experience <coordinating ..., documenting ..., supporting ...> provides a practical
  foundation for <requirement in the ad's words>." Every item in that sentence is backed by facts. Readiness to learn
  (`identity.learning_disposition`) is for interview preparation, not the letter. The CV never mentions missing items.
- Values: demonstrated with facts; at most ONE literal employer value, anchored to a fact (record it).
- Addressed to a name or team; never "To Whom It May Concern". Date = generation date.
- Letter and CV never contradict any fact, figure or phrase. The letter compresses, never stretches.

## 6. Selection criteria statement (only when the portal asks)
`statement` block in content.json. Without portal format: separate doc, **two pages recommended** (the user,
2026-11-27: the space shows competence in detail; max 2, or the plan's `max_pages`). Aim for about
900-1,100 words in total (~535 words fill one page); one heading per criterion with the LITERAL ad wording,
about 220-300 words per criterion, and a short final block for "highly regarded" (`block: highly_regarded`).
Fill the space with more real detail from facts (context, what you did, how, the measured result), never
with padding or repetition.
**STAR, always** (the user, 2026-11-27). Each criterion = one concrete case written in this order:
- **Situation**: where, when, the context and the problem (one or two sentences).
- **Task**: what was yours to solve or deliver.
- **Action**: what YOU did, step by step, first person (the longest part; "I", team work named as team work).
- **Result**: the outcome with its magnitude from facts, and, in one sentence, what it means for this role.
Write it as prose without the labels "Situation:" etc. In content.json each criterion also carries
`"star": {"situation": "...", "task": "...", "action": "...", "result": "..."}`, each value an excerpt copied
word for word from its `text`, in that order; `hcb statement` in `bin/hcb engine run` fails a criterion
without it. Chile first, may use evidence the CV left out. Degree criterion: the Engineers Australia skills
assessment project (`ea_skills_assessment`), always as team work. Missing requirements: at most one learning
sentence in the desirables block, same rule as the letter (§5), never a list or an apology.
When the portal sets a different structure (e.g. a Short Form Application with integrated HOW/WHY), keep its
headings and still tell every example in STAR order.

## 7. Verification
Automatic (must be green before judgement): `bin/hcb engine run --folder <v>` = fit.py + verify.py +
ats_check.py + keyword_check.py; `engine_unchanged` must be true.
Judgement, only these five:
1. Every Skills term has its backing bullet; no evidence sentence duplicated between Skills and Experience.
2. Every achievement bullet has its full chain, evidence closing the same bullet.
3. De-inflation: every noun phrase survives "what exactly was it?".
4. No Transferable written as Direct.
5. Nothing would fail an interview defensibility test.
Letter extras: every essential criterion has a paragraph; each paragraph has a verifiable fact with a
magnitude; no list of missing items, no apology (at most one learning sentence with proof of fast learning);
the close says something only the user could say.

## 8. Delivery notes for the PM (the user's instructions)
- If the ad names a hiring manager with a contact, recommend the user calls before applying and suggest
  2-3 concrete questions (see the daily digest call suggestion). The system never calls.
- If the ad is a republication, flag it and check the new version avoids the earlier weaknesses.
- SEEK and similar may auto-fill "current role" from the first CV entry: tell the user to check that field.

## Final rule
Between a stronger claim and a truer one, the truer wins. Between two equally true claims, the one
that sells wins: make transferable skills visible in the ad's words, say where they come from.

## Rules v2 (P-9, approved 2026-11-20): use for every new CV
- Set `"rules_version": "v2"` in content.json. Full rules: `engine/rules/cv.md`, section "Reglas v2".
- Write the bullets first; write the **summary last, as the hook for this offer**, with the §4 Summary formula
  (2026-11-28): breadth first, ad verbs, AI per level, credential; up to 90 words, at most one number, no target line
  about personal aims. Fill `summary_claims` (each claim -> the evidence/credential ids that prove it below).
- Evidence without an employer (`role: null`, e.g. a personal AI project) goes in `projects`, keeping its
  `attribution_rule`. Optional `experience_headings` per block. Skills up to 8 terms per line.
- Percentages derived from a verified before/after pair: always with the base, "approximately".
- Ended roles in the past tense; keep the availability line; an aim (gap keyword) goes in the target line,
  never in the capability line.
- Layout: use `"layout": "compact"` and `"bullet_headlines": false` by default (the user, 2026-11-20); keep each employer line short enough for one line.
