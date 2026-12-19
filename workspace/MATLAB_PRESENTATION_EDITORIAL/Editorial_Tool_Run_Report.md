# Editorial tool runs

The editable PowerPoint and PDF are a separate revision of the optimized MATLAB presentation. The runs targeted 16 short visible passages. The approved copy was compared with the engineering report and the figures. The build script applies only the approved text replacements. The original optimized files remain available with their original hashes.

## Repository inventory

The nine GitHub links identify eight distinct repositories. The link to Blader’s `SKILL.md` and the Blader repository refer to the same checkout. MyClaw is an additional skill distribution. Installations and executable dependencies were kept in the project’s `tool_review` directory.

| Source | Pinned checkout | Local run and contribution |
| --- | --- | --- |
| [AhmadHassan-BTed/Turnitout-Humanizer](https://github.com/AhmadHassan-BTed/Turnitout-Humanizer) | `be809376fae9337e85ced6f323b323add10af7e9` | Served the static checkout on loopback and checked its HTTP response. Used the manual’s before-and-after review principle. The rewrite engine is offered through a hosted service and its implementation is absent from the checkout. |
| [kevin0818-lxd/turnitout-essay-humanizer](https://github.com/kevin0818-lxd/turnitout-essay-humanizer) | `98eca34d65ab7f53880ef098665b8f5e2489ebe8` | Installed the Python dependencies. Ran the repository’s sentence grouping and direct candidate generator with local Ollama inference. Its results helped check the Mode I qualification and the wording of the 5% threshold. |
| [blader/humanizer](https://github.com/blader/humanizer) | `a32f24407364c74c812b43c15926d638bee1e072` | Installed the Markdown skill and applied its editorial rules with a local model. The opening sentence comes from this pass. The encounter caption was edited from its proposal. |
| [harshaneel/humanize](https://github.com/harshaneel/humanize) | `9c3dec34dc8e0ed9d26de14a869900a714da8f9e` | Installed the Markdown skill and applied its guidance on redundancy and meaningful qualifications to six passages. Its conservative readings were used during the Monte Carlo and sensitivity caption reviews. |
| [devswha/patina](https://github.com/devswha/patina) | `9ad44bcf45c675914c254c1839eaf4d3acf49f7e` | Ran the installed Node CLI in technical mode through a loopback endpoint. Its completed text-only pass retained three candidate passages. |
| [Aboudjem/humanizer-skill](https://github.com/Aboudjem/humanizer-skill) | `ae6ce56474cd68d1eb130f1a4c9984a7befcafc2` | Installed the Markdown skill and ran the repository’s numeric and factual token comparison on the approved edits. Its proposals helped review the independent volume thresholds, numerical integration and synthetic validation wording. |
| [lynote-ai/humanize-text](https://github.com/lynote-ai/humanize-text) | `3be99a5e83cef690dcdedb49dc0aa656c259e55b` | Installed the repository’s Python dependencies and ran its OpenAI-compatible client with a technical copyedit prompt and a loopback endpoint. The four outputs served as conservative second readings. |
| [DadaNanjesha/AI-Text-Humanizer-App](https://github.com/DadaNanjesha/AI-Text-Humanizer-App) | `eeea9f13805d21a91071beae0f1403fcfe9165b1` | Ran its installed Python engine using the public MiniLM weights offline. A contraction-expansion control passed. All 16 technical passages were retained by this pass. |
| [MyClaw Humanizer](https://myclaw.ai/skills/humanizer) | ClawHub package v1.0.0, embedded skill v2.1.1 | Installed the package locally and applied its concise technical writing rules. Its proposed Mode I caption kept the asymptotic-field qualification. |

The editorial runs used local inference and local copyediting. Public repositories, dependencies and model weights were downloaded. Presentation text and research files stayed on this machine. The audit records wording decisions and mechanical checks.

Kevin’s published Gemma weights and LoRA adapter loaded with the Windows MLX CPU launcher. The full CLI pass and a reduced single-candidate pass were stopped without a caption after roughly 12 and 4 minutes, respectively. The completed Ollama run used Kevin’s original candidate selection and cleanup code with local inference. It surfaced the distinction between a penalty that starts above 5% and one that starts at the threshold.

## Rebuild and traceability

- `Approved_Editorial_Changes.json` identifies each accepted change and its review basis. `scripts/editorial_inputs.json` contains the original captions.
- `editorial_runs/` holds the local tool outputs and the factual token comparisons.
- `scripts/apply_editorial.py` patches the editable slide text in a copy of the optimized file. `scripts/export_editorial.ps1` saves the PDF and the full-resolution renders using Microsoft PowerPoint.
- `scripts/verify_editorial.py` checks the package, edited text, equation objects, source preservation and rendered slides.
- Scientific provenance follows the optimized presentation’s `Equation_Figure_Mapping_Optimized.csv` and `Figure_Source_Manifest.json`. The figures and cited source labels carry forward byte for byte.

The rebuild scripts use the sibling `MATLAB_PRESENTATION_OPTIMIZED` directory as their source. The local checkouts, Python environments, Node dependencies and model weights remain in `tool_review`. The delivery archive contains the presentation, run receipts, source mapping and scripts.
