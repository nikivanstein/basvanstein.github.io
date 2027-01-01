---
title: "Opening the Black-Box Operator: Mechanistic Interpretability for LLM-Driven Algorithm Design"
collection: publications
permalink: /publication/2026-12-10-Opening-the-Black-Box-Operator-Mechanistic-Interpretability-for-LLM-Driven-Algorithm-Design
date: 2026-12-10
venue: 'arXiv preprint arXiv:2612.16837'
citation: ' Niki van Stein, &quot;Opening the Black-Box Operator: Mechanistic Interpretability for LLM-Driven Algorithm Design.&quot; arXiv preprint arXiv:2612.16837, 2026.'
authors:
- Niki van Stein
paperurl: https://arxiv.org/abs/2612.16837
arxiv: '2612.16837'
pdf: https://arxiv.org/pdf/2612.16837
venue_type: preprint
abstract: >-
  Large language models made it possible to design metaheuristics automatically. These automated
  algorithm design methods use these language models as a black-box variation operator. Unlike
  classical evolutionary operators, we do not know what information it uses or how to control it. In
  this work, we open this operator with mechanistic interpretability, reading and editing the
  model's activations while it generates optimization heuristics. We investigate what it knows, what
  it listens to and how to control it. We can read from the model's state of the code it writes, if
  a generated algorithm will crash or not (AUROC 0.85) and this transfers to an unseen problem. We
  also show that the models do not act on the score of a single parent, they mostly follow the
  parent code and the error trace in the prompt. Finally, we propose to steer the language model
  mechanistically to generate either more exploration or exploitation focused algorithms. Steering
  towards exploitation narrows the design space and lowers performance on MA-BBOB (-0.19 AOCC),
  while exploring after an unsteered start improves it. Which steering strength and direction help
  depends on the problem. Steering gives us a continuous parameter to control next to the prompt and
  the temperature.
---
