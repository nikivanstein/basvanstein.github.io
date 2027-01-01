---
title: "LLM-OpBench: Efficient Benchmarking and Selection of LLM Operators for Automated Algorithm Design"
collection: publications
permalink: /publication/2026-12-07-LLM-OpBench-Efficient-Benchmarking-and-Selection-of-LLM-Operators-for-Automated-Algorithm-Design
date: 2026-12-07
venue: 'arXiv preprint arXiv:2612.11438'
citation: ' Iryna Kovalchyk,  Koen Simonides,  Thiago Rios,  Thomas Bäck,  Anna V. Kononova,  Niki van Stein, &quot;LLM-OpBench: Efficient Benchmarking and Selection of LLM Operators for Automated Algorithm Design.&quot; arXiv preprint arXiv:2612.11438, 2026.'
authors:
- Iryna Kovalchyk
- Koen Simonides
- Thiago Rios
- Thomas Bäck
- Anna V. Kononova
- Niki van Stein
paperurl: https://arxiv.org/abs/2612.11438
arxiv: '2612.11438'
pdf: https://arxiv.org/pdf/2612.11438
venue_type: preprint
abstract: >-
  Large language model-driven evolutionary frameworks such as LLaMEA discover optimization
  algorithms by using prompts as variation operators. Despite their central role in the search
  process, these variation operators are chosen ad hoc (typically uniformly at random), and their
  cost and effectiveness across the search are largely unknown. In this paper, we propose
  LLM-OpBench a benchmarking methodology for evaluating prompt operators through isolated
  parent-child comparisons, allowing their individual effects to be assessed independently of
  population dynamics and selection processes in full evolutionary runs, which requires less cost
  than full runs. We experimentally evaluate ten mutation and crossover operators on the MA-BBOB
  benchmark suite with two LLM backbones (Gemini-3-flash and Qwen3-Coder). We also propose and
  evaluate offline and adaptive online operator selection strategies using complete evolutionary
  runs to determine whether informed operator selection improves optimization performance compared
  to uniform random selection. The results show that prompt operators differ in reliability in
  generating valid offspring, step size, and effect on code structure, and their utility depends on
  parent fitness. There is no single operator that performs best throughout the whole search.
  Furthermore, crossover operators perform competitively with mutation in isolation and contribute
  the most to improvements in later generations. Finally, informed operator selection strategies
  like SW-UCB-L consistently outperform uniform random sampling for both LLM backbones. All three
  informed operator selection strategies outperform random selection from generation 10 onward for
  Gemini-3-flash, while for Qwen3-Coder, this advantage appears after the first generation. Our
  results show that operator choice should be treated as an explicit, learnable component of
  automated algorithm design.
---
