# Contributing

Maintainer: Gaurav Bansal (@bgaurav7).

1. Fork the repository and create a branch from `main`.
2. Keep each pull request to one change, with tests where the code allows.
3. Open a pull request into `main`. It needs the maintainer's approval.

Never commit secrets, keys, certificates or model files.

By contributing, you agree that your contribution is licensed under the terms
in the License section of the [README](README.md#license).

## Publishing the dataset

`.github/workflows/dataset.yml` validates every pull request. After a merge to `main` that changes the data or the README, or when started by hand from the Actions tab, it uploads to `bgaurav7/edge-mmeval` on Hugging Face. The upload job runs in the `huggingface` GitHub environment, which holds the `HF_TOKEN` secret and requires the maintainer's approval.
