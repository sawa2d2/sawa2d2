<p align="center">
  <img src="assets/header.svg" width="960" alt="sawa2d2 — infrastructure, developer environments, and emergent systems. A schematic connects shell, Terraform, KVM and Kubernetes." />
</p>

I build infrastructure, shape my shell and editor environment, and explore how simple rules produce complex behavior.

<p align="center">
  <img src="assets/dashboard.svg" width="960" alt="Public GitHub dashboard: repository count, language bytes, and repositories ordered by their latest push timestamp. Exact values and collection time are in data/public-github.json." />
</p>

### `01 / infrastructure & environment`

| Project | What lives here |
| :-- | :-- |
| [dotfiles](https://github.com/sawa2d2/dotfiles) | Bash/Zsh, Vim/Neovim, and a Nix Home Manager environment. |
| [k8s-on-kvm](https://github.com/sawa2d2/k8s-on-kvm) | Terraform/libvirt VM scaffolding and configuration for Kubernetes, Minikube, and OKD. |
| [terraform-libvirt-modules](https://github.com/sawa2d2/terraform-libvirt-modules) | VM modules using cloud-init or Ignition, with bridged and NAT networking. |

### `02 / emergent behavior`

| Project | What lives here |
| :-- | :-- |
| [boids-kotlin](https://github.com/sawa2d2/boids-kotlin) | A flocking simulation built with Kotlin and Processing. |
| [youngs-activator-inhibitor-model](https://github.com/sawa2d2/youngs-activator-inhibitor-model) | A Java cellular automaton implementing Young's model of vertebrate skin patterns. |

<details>
<summary>Dashboard notes & regeneration</summary>

Data comes directly from the [GitHub REST API](https://docs.github.com/en/rest/repos/repos), collected at the UTC time shown in the dashboard. No external statistics-image services.

- **Public repositories:** all repositories owned by `sawa2d2` returned by the public user endpoint, including forks and archives. Private repositories are excluded even when a token is supplied.
- **Language composition:** sum of GitHub's detected language bytes across those repositories' default branches, including forks and archives. This measures source composition, not skill, effort, or lines of code. The five largest languages are shown individually; the remainder is grouped as Other.
- **Recent push log:** the five repositories with the latest non-null `pushed_at`, showing each repository's most recent push time in UTC. These are repository timestamps, not an event feed, commit counts, or proof of personal authorship.
- The exact public inputs are saved in [`data/public-github.json`](data/public-github.json). A failed fetch leaves the existing artifacts intact and exits with an error.

Regenerate with Python 3.10+ (standard library only):

```sh
python3 scripts/generate_dashboard.py
```

An optional `GITHUB_TOKEN` environment variable increases the API rate limit. Never put a token in a file or command argument. The daily workflow can also be run manually; when enabled in a published repository, it commits only the generated SVG and public data snapshot. Scheduled workflows may be delayed or disabled by GitHub for inactive repositories.

</details>
