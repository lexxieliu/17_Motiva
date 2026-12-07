# Measured workflow evaluation

Mode `live`.

2 points each for owned persisted action, editable action persistence, reflection/history persistence, scoped API retrieval, and expected suggestion source. This is a workflow score. Human semantic AI quality must be rated separately.

| Test | Input | Expected Behavior | Actual Output | Quality (1–10) | Latency |
| --- | --- | --- | --- | --- | --- |
| 1 | Start a chemistry reaction-rates review / start / 15 min | Save a scoped check-in, suggest an editable action, persist a reflection, and retrieve it through history/API. | Open your textbook or lecture slides to the first page of the reaction rates chapter and write down the definition of reaction rate as your first note. This creates an immediate, low-stakes entry point into the material. (ai) | 10 | 4775.02 ms |
| 2 | Attempt one calculus derivative problem / confidence / 10 min | Save a scoped check-in, suggest an editable action, persist a reflection, and retrieve it through history/API. | Open your textbook or notes to find the derivative rule for a simple power function you already know. Write down that specific formula and apply it to just the first term of your problem. (ai) | 10 | 4221.34 ms |
| 3 | Connect statistics to my education research / value / 8 min | Save a scoped check-in, suggest an editable action, persist a reflection, and retrieve it through history/API. | Find one recent education research paper you find interesting and identify exactly which statistical test they used to support their main conclusion. Reflect on how knowing that specific test helps you understand or critique their argument better. (ai) | 10 | 4071.29 ms |
| 4 | Review one SQL join example before class / time / 5 min | Save a scoped check-in, suggest an editable action, persist a reflection, and retrieve it through history/API. | Open your textbook or lecture notes to the specific page showing a basic INNER JOIN example. Read just that single query and trace how it combines data from the two tables. (ai) | 10 | 4272.2 ms |
| 5 | Outline the opening of a literature review / other / 12 min | Save a scoped check-in, suggest an editable action, persist a reflection, and retrieve it through history/API. | Jot down the three main themes or arguments you want to present in your literature review's introduction. Create this list as a simple bulleted outline to serve as your opening roadmap. (ai) | 10 | 3518.04 ms |

Latency measures the check-in POST. Offline latency includes no provider request. Temporary test accounts and their database were removed after the run.
