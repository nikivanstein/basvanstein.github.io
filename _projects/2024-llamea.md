---
title: "LLaMEA"
excerpt: "Large Language Evolutionary Algorithm for the automatic design of algorithms."
collection: projects
year: 2024
naco_url: "https://naco.liacs.nl/projects/2024-llamea/"
permalink: /projects/llamea
header:
  teaser: "llamea.png"
  og_image: "llamea.png"

people:
  - shahane
  - yin
  - raponi
  - kononova
  - back
  - stein

projects:
  - 2022-xaipre
  - 2023-ai4oversight
---

<p>{% include img.html src="/img/projects/llamea-wide.png" class="img-fluid" alt="LLaMEA: A Large Language Model Evolutionary Algorithm for Automatically Generating Metaheuristics" sizes="(max-width: 760px) 100vw, 720px" loading="eager" fetchpriority="high" %}</p>

LLaMEA, or Large Language Model Evolutionary Algorithm, is an innovative framework developed by the XAI research group at NACO with the lead of Niki van Stein. It leverages large language models (LLMs), such as GPT-4, to automate the generation and refinement of algorithms such as metaheuristic optimizers. By iteratively evolving algorithms based on performance metrics and runtime evaluations, LLaMEA streamlines the optimization process without requiring extensive prior algorithmic knowledge. 

See also the introductory [Youtube video](https://www.youtube.com/embed/LtFc8K5Uc4w).

Key features of LLaMEA include:

- **Automated Algorithm Generation**: Utilizes GPT models to create and enhance algorithms automatically.

- **Performance Evaluation**: Integrates with IOHexperimenter and other evaluators for real-time feedback, guiding the evolutionary process.

- **Customizable Evolution Strategies**: Allows configuration of strategies to effectively explore algorithmic design spaces.

- **Extensible and Modular Design**: Offers flexibility for users to incorporate other models and evaluation tools.

This framework is particularly beneficial for both research and practical applications in fields where optimization is crucial. For more details, including installation instructions and usage guidelines, please visit the project's [Github Repository](https://github.com/XAI-liacs/LLaMEA).
In addition, a accompanying benchmarking framework with additional real-world problems and baselines is available in the [BLADE Github Repository](https://github.com/XAI-liacs/BLADE).

## Awards

The research on LLaMEA and generated algorithms from LLaMEA have won the following prestiguous awards:

🥈 Silver Award at the [GECCO 2025 Humies competition](https://gecco-2025.sigevo.org/Humies-Awards)  
🏅 Winner of the [GECCO 2025 Any-Time Performance for Affine BBOB competition](https://gecco-2025.sigevo.org/Competition-Awards#AA4AffineBBOB_Competition)  
🏅 Winner of the [GECCO 2024 Any-Time Performance for Affine BBOB competition](https://gecco-2024.sigevo.org/Competition-Awards.html#Anytime_Algorithms_for_Many-affine_BBOB_Functions)

## Related papers
<h3 style="clear:both">Methodology</h3>
<div class="grid__wrapper">

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://dl.acm.org/doi/abs/10.1109/TEVC.2024.3497793" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea1.png" alt="LLaMEA: A Large Language Model Evolutionary Algorithm for Automatically Generating Metaheuristics" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://dl.acm.org/doi/abs/10.1109/TEVC.2024.3497793" target="_blank" rel="permalink">LLaMEA</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">A Large Language Model Evolutionary Algorithm for Automatically Generating Metaheuristics.</p>
    </article>
  </div>

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://dl.acm.org/doi/10.1145/3731567" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea2-hpo.png" alt="In-the-loop hyper-parameter optimization for LLM-based automated design of heuristics" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://dl.acm.org/doi/10.1145/3731567" target="_blank" rel="permalink">In-the-loop Hyper-parameter Optimization</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">LLM-based automated design of heuristics.</p>
    </article>
  </div>

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://link.springer.com/chapter/10.1007/978-3-031-90065-5_25" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea3-mutation.png" alt="Controlling the mutation in large language models for the efficient evolution of algorithms" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://link.springer.com/chapter/10.1007/978-3-031-90065-5_25" target="_blank" rel="permalink">Controlling the Mutation</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">Efficient evolution of algorithms with large language models.</p>
    </article>
  </div>

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://arxiv.org/abs/2505.21034" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea4-bo.png" alt="LLaMEA-BO: A Large Language Model Evolutionary Algorithm for Automatically Generating Bayesian Optimization Algorithms" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://arxiv.org/abs/2505.21034" target="_blank" rel="permalink">LLaMEA-BO</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">Automatically generating Bayesian Optimization algorithms.</p>
    </article>
  </div>

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://arxiv.org/abs/2505.15741" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea5-survey.png" alt="Evolutionary Computation and Large Language Models: A Survey of Methods, Synergies, and Applications" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://arxiv.org/abs/2505.15741" target="_blank" rel="permalink">Survey on EC and LLMs</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">A survey of methods, synergies, and applications in LLM-driven evolutionary computation.</p>
    </article>
  </div>

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://arxiv.org/abs/2601.21511" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea-sage-final.png" alt="LLaMEA-SAGE: Guiding Automated Algorithm Design with Structural Feedback from Explainable AI" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://arxiv.org/abs/2601.21511" target="_blank" rel="permalink">LLaMEA-SAGE</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">Guiding automated algorithm design with structural feedback from explainable AI.</p>
    </article>
  </div>

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://arxiv.org/abs/2607.08791" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea-mobo-final.png" alt="LLM-Driven Evolutionary Generation of Multi-Objective Bayesian Optimization Algorithms" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://arxiv.org/abs/2607.08791" target="_blank" rel="permalink">Multi-Objective BO</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">LLM-driven evolutionary generation of multi-objective Bayesian optimization algorithms.</p>
    </article>
  </div>

</div>

<h3 style="clear:both">Benchmarking and Analysis</h3>
<div class="grid__wrapper">

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://dl.acm.org/doi/10.1145/3712256.3726328" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea6-ceg.png" alt="Code evolution graphs: Understanding large language model driven design of algorithms" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://dl.acm.org/doi/10.1145/3712256.3726328" target="_blank" rel="permalink">Code Evolution Graphs</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">Understanding large language model driven design of algorithms.</p>
    </article>
  </div>

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://dl.acm.org/doi/10.1145/3712255.3734347" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea9-blade.png" alt="BLADE: Benchmark suite for LLM-driven Automated Design and Evolution of iterative optimisation heuristics" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://dl.acm.org/doi/10.1145/3712255.3734347" target="_blank" rel="permalink">BLADE</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">Benchmark suite for LLM-driven automated design and evolution of iterative optimisation heuristics.</p>
    </article>
  </div>

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://arxiv.org/abs/2507.03605" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea7-behaviour.png" alt="Behaviour Space Analysis of LLM-driven Meta-heuristic Discovery" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://arxiv.org/abs/2507.03605" target="_blank" rel="permalink">Behaviour Space Analysis</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">Analysis of LLM-driven meta-heuristic discovery.</p>
    </article>
  </div>

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://arxiv.org/abs/2603.02792" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea-priors-final.png" alt="From Heuristic Selection to Automated Algorithm Design: LLMs Benefit from Strong Priors" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://arxiv.org/abs/2603.02792" target="_blank" rel="permalink">LLMs Benefit from Strong Priors</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">From heuristic selection to automated algorithm design.</p>
    </article>
  </div>

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://arxiv.org/abs/2612.11438" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea-opbench.png" alt="LLM-OpBench: Efficient Benchmarking and Selection of LLM Operators for Automated Algorithm Design" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://arxiv.org/abs/2612.11438" target="_blank" rel="permalink">LLM-OpBench</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">Efficient benchmarking and selection of LLM operators for automated algorithm design.</p>
    </article>
  </div>

</div>

<h3 style="clear:both">Real World Applications</h3>
<div class="grid__wrapper">

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://dl.acm.org/doi/10.1145/3712255.3734288" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea8-optics.png" alt="Optimizing Photonic Structures with Large Language Model Driven Algorithm Discovery" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://dl.acm.org/doi/10.1145/3712255.3734288" target="_blank" rel="permalink">Optimizing Photonic Structures</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">Large language model driven algorithm discovery for photonic structure optimization.</p>
    </article>
  </div>

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://arxiv.org/abs/2602.04529" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea-proxy.png" alt="Landscape-aware Automated Algorithm Design: An Efficient Framework for Real-world Optimization" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://arxiv.org/abs/2602.04529" target="_blank" rel="permalink">Landscape-aware AAD</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">An efficient framework for automated algorithm design on real-world optimization problems.</p>
    </article>
  </div>

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://arxiv.org/abs/2601.18846" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea-problems.png" alt="LLM Driven Design of Continuous Optimization Problems with Controllable High-level Properties" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://arxiv.org/abs/2601.18846" target="_blank" rel="permalink">Designing Optimization Problems</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">LLM-driven design of continuous optimization problems with controllable high-level properties.</p>
    </article>
  </div>

  <div class="grid__item">
    <article class="archive__item" itemscope="" itemtype="http://schema.org/CreativeWork">
      <div class="archive__item-teaser">
        <a href="https://arxiv.org/abs/2608.16416" target="_blank" rel="permalink">
          {% include img.html src="/img/llamea/llamea-lace-final.png" alt="Evolving Executable Pipeline Programs for AutoML with Language Models" sizes="(max-width: 600px) 100vw, 170px" %}
        </a>
      </div>
      <h2 class="archive__item-title" itemprop="headline">
        <a href="https://arxiv.org/abs/2608.16416" target="_blank" rel="permalink">AutoML Pipeline Programs</a>
      </h2>
      <p class="archive__item-excerpt" itemprop="description">Evolving executable pipeline programs for AutoML with language models.</p>
    </article>
  </div>

</div>

