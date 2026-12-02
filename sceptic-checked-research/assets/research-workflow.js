// Sceptic-checked research run: three researchers in parallel, then one sceptic.
//
// Generalised from three workflow scripts run in one session. It assumes a
// workflow runner that provides `args`, `phase()`, `log()`, `agent(prompt,
// { label, phase, schema })` and `parallel([...functions])`, and lets the
// script end with a top-level `return`. Adapt the calls if your runner differs.
//
// Fill in every <...> placeholder before running. Pass today's date as
// args.date: workflow scripts could not call Date.now() or new Date().

// FILL IN in `meta`: a short kebab-case name, a one-line description of the
// question, and the three angles in a few words each. Keep `meta` a pure
// literal with no comments or computed values inside it: the scripts that ran
// had it that way.
export const meta = {
  name: '<topic>-research',
  description: '<What is researched, for which project>; sceptic check',
  phases: [
    { title: 'Research', detail: '<angle 1>; <angle 2>; <angle 3>' },
    { title: 'Sceptic', detail: 're-check the claims the verdict rests on' },
  ],
}

// The shared context block. It goes at the top of every prompt, because each
// agent starts with no memory of the project.
const CONTEXT = `Context: the owner runs <the project in two to four lines: what it is, what it does, the parts that matter for this question>.
On ${args.date} the owner asked, verbatim: "<the owner's question, word for word, typos included>".
<One line on what probably prompted the question, if known.>
Owner's binding rules:
- <rule 1, quoted where possible>;
- <rule 2>;
- <rule 3>.
The project's levers (use them to size every effect):
- <for example: a clock error shifts the position about N m per ms>;
- <for example: height error gives about N m of horizontal error per metre>.
Earlier research: <relative path or short description>. Build on it; don't redo it.
Rules for you: read-only. Do not create, edit or delete any file anywhere, except temporary files inside <scratch folder> if your tools need them. The project's files may belong to another session. <Folders to skip, e.g. old copies of the code.> Put no personal details in web searches. Today is ${args.date}. Prefer primary sources (<the kinds that count here: maker pages, regulator filings, datasheets, papers, official docs>) and give the date of each source. Tag every claim: [V] checked in the primary source, [S] secondary or trade source only, [A] assumed or inferred, [C] computed by you (show the numbers). Write in plain English.`

// The researchers' report schema.
const REPORT = {
  type: 'object',
  properties: {
    summary: { type: 'string', description: 'At most 250 words' },
    verdict: { type: 'string', description: 'One or two sentences answering the question for your angle' },
    claims: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          text: { type: 'string' },
          tag: { type: 'string', enum: ['V', 'S', 'A', 'C'] },
          sources: { type: 'array', items: { type: 'string' } },
          source_dates: { type: 'string' },
        },
        required: ['text', 'tag', 'sources'],
      },
    },
    // For build questions: keep first_tests. For pure fact questions you may drop it
    // (and remove it from `required`).
    first_tests: { type: 'array', items: { type: 'string' }, description: 'Cheapest tests that would settle the open points, in order' },
    open_questions: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'verdict', 'claims', 'first_tests', 'open_questions'],
}

// Angle 1: the facts about the thing itself.
const R1 = `${CONTEXT}

Your angle: what <the thing> actually is, as of ${args.date}. Answer from sources:
1. <the basic factual question: does it exist, who makes or runs it, what does it do>
2. <specifications that matter to this project: bands, sizes, power, rates, versions>
3. <availability: who can buy it, price, licence or legal status where the owner lives>
4. <the news or claim that prompted the question: what is established and what is only claimed, and by whom?>
Start with <primary sources to read first>, then look further.`

// Angle 2: the physics or engineering fit with this project, with numbers.
const R2 = `${CONTEXT}

Your angle: would <the thing> fit this project, in numbers?
Read first (read-only): <project files and sections, with line numbers where known>.
(a) <the core calculation: compute X for the owner's case and compare with the current design. Show your numbers.>
(b) <published work that tried the same, with its accuracy and what infrastructure it needed>
(c) <does it keep the owner's binding rules?>
Give a verdict: what it would take, and roughly how much work.`

// Angle 3: the alternatives, the market, or a second way the thing could help.
const R3 = `${CONTEXT}

Your angle: <the alternatives / the market / a second way the thing could help the project>.
Read (read-only): <project files that give the sizes, budgets or needs this angle compares against>.
Then compare <the thing> with <the realistic alternatives the owner can actually buy or use, where they live, now> on <availability, size, weight, power, price, running cost, licensing, fit to the owner's rules>.
Give a verdict: is <the thing> sensible for this, and if not, what is?`

phase('Research')
const angles = [
  // FILL IN: short keys for the three angles; they label the reports in raw.json.
  { key: '<angle-1-key>', prompt: R1 },
  { key: '<angle-2-key>', prompt: R2 },
  { key: '<angle-3-key>', prompt: R3 },
]
// parallel() is the barrier: the sceptic needs all three reports.
// A researcher that fails returns null, so filter.
const reports = (await parallel(angles.map(a => () =>
  agent(a.prompt, { label: `research:${a.key}`, phase: 'Research', schema: REPORT })
    .then(r => r ? { key: a.key, ...r } : null)))).filter(Boolean)
log(`${reports.length}/3 research reports back`)

phase('Sceptic')
const sceptic = await agent(`${CONTEXT}

You are the sceptic. Three researchers answered parts of the owner's question. Their reports, as JSON:
${JSON.stringify(reports, null, 1)}

Your job:
1. Pick the 10-20 claims the answer rests on, especially:
- <the deciding fact 1>;
- <the deciding number 2>;
- <availability, price or legal status, where it decides>.
2. Check each claim against its source yourself (fetch it). Recompute <the deciding numbers> independently and show the arithmetic. Mark each claim confirmed, corrected or unsupported. If you cannot verify a claim, mark it unsupported; default to unsupported when in doubt.
3. List the corrections to the reports.
4. Then give the bottom line in at most 8 short bullets: <the question in the owner's terms, split by case if the answer may differ: (a) ..., (b) ...>, and what the owner should do instead or next, with the cheapest first tests in order.
Be precise and honest, not enthusiastic.`, {
  label: 'sceptic', phase: 'Sceptic', schema: {
    type: 'object',
    properties: {
      checks: {
        type: 'array',
        items: {
          type: 'object',
          properties: {
            claim: { type: 'string' },
            verdict: { type: 'string', enum: ['confirmed', 'corrected', 'unsupported'] },
            evidence: { type: 'string' },
            source: { type: 'string' },
          },
          required: ['claim', 'verdict', 'evidence'],
        },
      },
      // FILL IN: one string field per independent recomputation you asked for,
      // e.g. power_budget, cpu_budget, clock_budget. Add each to `required`.
      recomputed_numbers: { type: 'string' },
      corrections_to_reports: { type: 'array', items: { type: 'string' } },
      first_tests: { type: 'array', items: { type: 'string' } },
      bottom_line: { type: 'array', items: { type: 'string' } },
      // For a "which is best" question, add a ranking, e.g.
      // ranking: { type: 'array', items: { type: 'object', properties: {
      //   rank: { type: 'number' }, option: { type: 'string' }, price: { type: 'string' },
      //   reasons: { type: 'array', items: { type: 'string' } },
      //   weaknesses: { type: 'array', items: { type: 'string' } } },
      //   required: ['rank', 'option', 'price', 'reasons', 'weaknesses'] } },
      // and tell the sceptic in its prompt in which order to weigh the criteria.
    },
    required: ['checks', 'recomputed_numbers', 'corrections_to_reports', 'first_tests', 'bottom_line'],
  },
})

// Keep everything: this becomes raw.json in the research folder.
return { reports, sceptic }
