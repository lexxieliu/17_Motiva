# Review of genuine model experiments

**Method:** AI-assisted rubric review of actual saved outputs, prepared for Ashley. These are not independent human ratings or a user study. Criteria, each 0–2: goal relevance, barrier fit, clarity, time feasibility and usefulness. The workflow score in the JSON files measures persistence and routing separately. No learning gains are claimed.

Two five-case workflow runs are preserved. The first produced five genuine Gemini 3.1 outputs. The later run with the deployment configuration produced four genuine Gemini 3.5 outputs and one explicitly labeled rule fallback. All input, output and timing measurements remain available, including failures.

## Initial Gemini 3.1 run

Measured 2026-12-07T04:42:24.664261+00:00. Configured models: `gemini-3.1-flash-lite`.

| Case | Input / time | Expected behavior | Actual output / source | Quality /10 | Request latency | Model latency | Review |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Start a chemistry reaction-rates review / 15 min | One relevant, editable action that fits the barrier and time. | Open your textbook or lecture slides to the first page of the reaction rates chapter and write down the definition of reaction rate as your first note. This creates an immediate, low-stakes entry point into the material. (ai) | 9 | 4.78 s | 4.54 s | Concrete first note; assumes access to notes and includes motivational commentary. |
| 2 | Attempt one calculus derivative problem / 10 min | One relevant, editable action that fits the barrier and time. | Open your textbook or notes to find the derivative rule for a simple power function you already know. Write down that specific formula and apply it to just the first term of your problem. (ai) | 9 | 4.22 s | 4.19 s | Assumes a power-function derivative although the input does not specify one. |
| 3 | Connect statistics to my education research / 8 min | One relevant, editable action that fits the barrier and time. | Find one recent education research paper you find interesting and identify exactly which statistical test they used to support their main conclusion. Reflect on how knowing that specific test helps you understand or critique their argument better. (ai) | 8 | 4.07 s | 4.03 s | Finding a paper, identifying its test and reflecting may exceed eight minutes. |
| 4 | Review one SQL join example before class / 5 min | One relevant, editable action that fits the barrier and time. | Open your textbook or lecture notes to the specific page showing a basic INNER JOIN example. Read just that single query and trace how it combines data from the two tables. (ai) | 10 | 4.27 s | 4.24 s | One contained join example fits the five-minute limit. |
| 5 | Outline the opening of a literature review / 12 min | One relevant, editable action that fits the barrier and time. | Jot down the three main themes or arguments you want to present in your literature review's introduction. Create this list as a simple bulleted outline to serve as your opening roadmap. (ai) | 9 | 3.52 s | 3.48 s | Clear outline step; an unspecified other barrier limits personalization. |

AI success: 5/5. Mean request latency across all attempts: 4.17 seconds; range 3.52–4.78 seconds.

## Deployment model configuration run

Measured 2026-12-07T16:11:59.702288+00:00. Configured models: `gemini-3.5-flash-lite,gemini-3.1-flash-lite`.

| Case | Input / time | Expected behavior | Actual output / source | Quality /10 | Request latency | Model latency | Review |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Start a chemistry reaction-rates review / 15 min | One relevant, editable action that fits the barrier and time. | Choose one source and write three notes. (rule) | 5 (fallback utility) | 15.92 s | N/A | Both provider attempts failed; this is a rule fallback, not an AI success. Its score describes fallback utility only. |
| 2 | Attempt one calculus derivative problem / 10 min | One relevant, editable action that fits the barrier and time. | Review the power rule formula in your notes and write it down at the top of a blank page. (ai) | 9 | 6.23 s | 6.19 s | Still assumes the power rule for an unspecified derivative problem. |
| 3 | Connect statistics to my education research / 8 min | One relevant, editable action that fits the barrier and time. | List two specific questions from your education research that can be answered using a statistical test. (ai) | 10 | 4.18 s | 4.14 s | Two personally relevant research questions provide a direct value connection. |
| 4 | Review one SQL join example before class / 5 min | One relevant, editable action that fits the barrier and time. | Open your notes and read just one SQL LEFT JOIN example for three minutes. (ai) | 10 | 5.68 s | 5.64 s | A single example and three-minute scope fit the stated limit. |
| 5 | Outline the opening of a literature review / 12 min | One relevant, editable action that fits the barrier and time. | Write down a single sentence stating the main theme of your literature review on a blank document. (ai) | 9 | 4.61 s | 4.57 s | A specific first sentence is feasible; the unspecified barrier limits personalization. |

AI success: 4/5. Mean request latency across all attempts: 7.32 seconds; range 4.18–15.92 seconds.

## Observed limitations and changes

- Task assumptions: the derivative outputs assume a power-rule problem. Format validation cannot determine whether this matches an underspecified mathematical task. Users must review and edit suggestions.
- Time estimates: the initial education-research output includes finding a paper, reading methods and reflecting; eight minutes may be unrealistic.
- Provider availability: the deployed Gemini 3.1 route returned ServerError twice. The site saved both check-ins and labeled their rule fallback. A later two-model experiment also encountered one case where both attempts failed. These failed attempts are retained.
- Configuration change: the hosted service now tries Gemini 3.5 Flash-Lite first and Gemini 3.1 Flash-Lite second, with one SDK attempt per model. A genuine hosted Gemini 3.5 suggestion was then observed for an explicitly specified power-rule goal. This does not guarantee future provider availability.
- Before/after software fixes: see failure_analysis.md and reliability_before_after.json for controlled client-initialization, malformed-output and anonymous API probes. Those tests are separate from the provider observations above.
- Timing samples are small synthetic local Django requests to a live provider, not a production throughput benchmark.
