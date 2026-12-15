# .github

The organisation-wide repository of [Open Heavy Machinery](https://github.com/Open-Heavy-Machinery).

- [`profile/README.md`](profile/README.md) is the public profile shown on the organisation's GitHub page: mission, how it started, projects, principles and how to get involved.
- [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md) and [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE/) (a failure, a proposal, and links to the wiki and the demos) are the organisation's default pull request and issue templates. GitHub uses them in every public repository of the organisation that has none of its own; a repository with its own `.github/ISSUE_TEMPLATE/` uses none of these issue templates ([GitHub's documentation](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file)). Each repository's own `CONTRIBUTING.md` says how to check a change there.
- [`SECURITY.md`](SECURITY.md) is the organisation's default security policy, used by every repository that has none of its own: these are practice tools never to be connected to real machinery, and a problem is reported privately through GitHub's private vulnerability reporting, enabled in every repository.
- `profile/banner-dark.svg` and `profile/banner-light.svg` are the banner for GitHub's dark and light themes. They use the same mark and palette as [the website](https://open-heavy-machinery.github.io): accent `#f0883e` on dark, `#bc4c00` on light (the lighter orange is too faint on white).

- [`tools/check_links.py`](tools/check_links.py) checks that every link of a page that stays inside the organisation resolves: a relative link, a file or directory of a repository at a branch, a tag or a commit, a release tag, a page of the website, the wiki or open-rig, and each anchor. It reads the other repositories from blobless clones, with no token. [`links`](.github/workflows/links.yml) runs it on this repository's pages on every pull request, on every push to `main` and every day, because a link to another repository's `main` breaks when that repository changes. The website runs the same script. `tools/test_check_links.py` tests it with no network.

The mission, the project list and their statuses must agree with each project's README and with the website. Change them together.
