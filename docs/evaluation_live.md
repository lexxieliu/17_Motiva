# Measured workflow evaluation

Mode `live`.

2 points each for owned persisted action, editable action persistence, reflection/history persistence, scoped API retrieval, and expected suggestion source. This is a workflow score. Human semantic AI quality must be rated separately.

| Test | Input | Expected Behavior | Actual Output | Quality (1–10) | Latency |
| --- | --- | --- | --- | --- | --- |
| 1 | Start a chemistry reaction-rates review / start / 15 min | Save a scoped check-in, suggest an editable action, persist a reflection, and retrieve it through history/API. | Choose one source and write three notes. (rule) | 8 | 15922.07 ms |
| 2 | Attempt one calculus derivative problem / confidence / 10 min | Save a scoped check-in, suggest an editable action, persist a reflection, and retrieve it through history/API. | Review the power rule formula in your notes and write it down at the top of a blank page. (ai) | 10 | 6226.67 ms |
| 3 | Connect statistics to my education research / value / 8 min | Save a scoped check-in, suggest an editable action, persist a reflection, and retrieve it through history/API. | List two specific questions from your education research that can be answered using a statistical test. (ai) | 10 | 4181.0 ms |
| 4 | Review one SQL join example before class / time / 5 min | Save a scoped check-in, suggest an editable action, persist a reflection, and retrieve it through history/API. | Open your notes and read just one SQL LEFT JOIN example for three minutes. (ai) | 10 | 5676.86 ms |
| 5 | Outline the opening of a literature review / other / 12 min | Save a scoped check-in, suggest an editable action, persist a reflection, and retrieve it through history/API. | Write down a single sentence stating the main theme of your literature review on a blank document. (ai) | 10 | 4606.12 ms |

Latency measures the check-in POST. Offline latency includes no provider request. Temporary test accounts and their database were removed after the run.
