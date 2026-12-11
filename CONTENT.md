# Adding to the portfolio

| Where | What to add |
| --- | --- |
| Home | A link to a public English CV when available. |
| Research → Technical notes | A title, a short takeaway, and a stable URL. Add a publication date for standalone notes. Use this section for experiment write-ups, reading notes, and public talks. |
| Projects | A project card on the index and a case study when there is enough material to show how it works. |
| Education | Add relevant public awards or credentials alongside the corresponding school or training. |

## Replacing a visible placeholder

Find the relevant `content-placeholder` block in the page HTML. Replace the prompts with the finished material and remove the status label. Add links only once their destinations exist.

- `index.html` holds the CV slot.
- `research.html` holds the research agenda, future writing, and talks.
- `experience.html` holds career milestones and public work examples.
- `education.html` holds academic work samples.
- `projects/index.html` holds the next case study slot.
- `projects/yuminquant.html` holds the factor results figure and its context.
- `projects/monte-carlo.html` holds future convergence and profiling experiments.

## Project case study

1. State the question or problem and what you built.
2. Explain the approach in two or three bullets or a labeled diagram.
3. Show one result with its units, time window or run settings, and a comparison when available.
4. Link to the public code, configuration, documentation, or demo that readers can use to reproduce the result.

Start with `projects/yuminquant.html` for a systems case study or `projects/monte-carlo.html` for a numerical benchmark. Add links to the relevant section in the case study’s “On this page” navigation.
