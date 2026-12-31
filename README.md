<a href="https://github.com/search?q=is%3Apr+author%3ACodeVishal-17+is%3Apublic+is%3Amerged+-user%3ACodeVishal-17+merged%3A2026-01-01..2026-12-31&amp;type=pullrequests">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/atlas-dark.svg">
    <img src="./assets/atlas-light.svg" width="100%" alt="Vishal Goyal · Machine learning and open source · Gwalior, India. The 37 dots in orbit represent my public pull requests merged into other projects in 2026." title="One dot for each of my 37 pull requests merged into other projects in 2026. View the list on GitHub.">
  </picture>
</a>

I’m a computer science student at ITM University in Gwalior, India. I mostly write Python.

My [first contribution to Open Climate Fix](https://github.com/openclimatefix/solar-consumer/pull/136) was a fix for a Docker image that thought every release was `0.0.0`. Four months later, I added [GenDA](https://github.com/openclimatefix/graph_weather/pull/216), a diffusion model that uses readings from weather sensors.

### What I’m working on

Can a weather model read data on two grids and make a forecast on a third? My [prototype for `graph_weather`](https://github.com/openclimatefix/graph_weather/pull/250) combines both inputs on a shared mesh. I’m [testing the third grid in my fork](https://github.com/CodeVishal-17/graph_weather/pull/1).

<a href="https://github.com/CodeVishal-17/graph_weather/blob/a33332950da93a0616efd4ee92f3ffd08c717c7d/tests/test_multigrid_fgn.py#L108-L157">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/mesh-dark.svg">
    <img src="./assets/mesh-light.svg" width="100%" alt="A test with 12 × 7 and 18 × 7 input grids, a shared icosahedral mesh and a 9 × 5 output grid." title="Open the test that checks the output shape and gradient flow.">
  </picture>
</a>

### Other work

- I added `make kfp-dev` to [Kubeflow Kale](https://github.com/kubeflow/kale/pull/970) to run a notebook as a local pipeline. Getting it to work [a second time](https://github.com/kubeflow/kale/pull/970#discussion_r4222343494) meant stopping the old server before rebuilding the directory it was serving.
- My [PyTorch Lightning patch](https://github.com/Lightning-AI/pytorch-lightning/pull/21470) lets you pass `weights_only` directly to `Fabric.load()` and `Fabric.load_raw()`.
- For my [software defect prediction study](https://github.com/CodeVishal-17/research-), I compared 23 release pairs across 11 Java projects. I wanted to know whether a model spots bugs more reliably in classes that keep the same name between releases.

---

I’m open to ML internships and open-source collaborations.

[goyalvishal7711@gmail.com](mailto:goyalvishal7711@gmail.com) &nbsp;·&nbsp; [LinkedIn](https://www.linkedin.com/in/codevishal17)
