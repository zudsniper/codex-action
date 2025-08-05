## GitHub Models in Actions - Key Takeaways

- **Permissions:** Workflows need `permissions: models: read` to access AI models. Also `contents: read` and `issues: write` for bug report example.
- **AI Inference Action:** `actions/ai-inference@v1` can be used to call leading AI models.
- **Model Selection:** Over 40 AI models available in the GitHub Models catalog. Model is specified using `model: mistral-ai/ministral-3b` (example).
- **Conditional Logic:** AI models can return fixed strings (e.g., 'pass') to enable AI-powered conditional logic in workflows.
- **gh CLI with gh-models extension:** Can be used to interact with models from the command line within a workflow.
- **Authentication:** `GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}` is used for authentication with GitHub API and models.

This article focuses on GitHub Models, which are an alternative to OpenAI Codex. However, the workflow structure, permissions, and general approach to integrating AI into GitHub Actions are highly relevant. We will need to adapt the `actions/ai-inference` part to directly call the OpenAI Codex API using a custom script or action, as there isn't a pre-built action for Codex. We will also need to handle the branch creation and PR submission using GitHub API calls, similar to how `gh pr view` and `gh issue list` are used in the examples.



## OpenAI API Authentication and Usage

- **Authentication:** OpenAI API key (`OPENAI_API_KEY`) is used for authentication. This should be stored as a GitHub secret.
- **API Calls:** The `openai.Completion.create` method is used to interact with the Codex models. Key parameters include `engine` (model name like `codex-1` or `codex-1-mini`) and `prompt`.

## GitHub API for Branch and PR Creation

- **Creating a Branch:** A POST request to `/repos/{owner}/{repo}/git/refs` is used. The payload needs `ref` (e.g., `refs/heads/new-branch-name`) and `sha` (the commit SHA the new branch will point to).
- **Creating a Pull Request:** A POST request to `/repos/{owner}/{repo}/pulls` is used. The payload needs `title`, `head` (the new branch name), `base` (the branch to merge into, e.g., `main`), and `body` (PR description).
- **Authentication:** GitHub Token (`GITHUB_TOKEN`) is used for authentication with the GitHub API. This is automatically available in GitHub Actions workflows.




## GitHub Action Architecture Design

### Inputs:
- `openai_api_key`: (Required) OpenAI API key. Should be a GitHub secret.
- `codex_model`: (Required) The Codex model to use (e.g., `codex-1`, `codex-1-mini`).
- `prompt`: (Required) The prompt to execute on the codebase.
- `base_branch`: (Optional) The base branch to create the new branch from. Defaults to `main`.
- `new_branch_prefix`: (Optional) A prefix for the new branch name. Defaults to `codex-`.
- `pr_title`: (Required) The title for the pull request.
- `pr_body`: (Optional) The body for the pull request. Defaults to a generic message.
- `target_files`: (Optional) A glob pattern or comma-separated list of files to include in the prompt context. Defaults to all files in the repository.

### Outputs:
- `new_branch_name`: The name of the newly created branch.
- `pull_request_url`: The URL of the created pull request.

### Workflow Steps:
1. **Checkout Repository:** Use `actions/checkout@v4` to get the codebase.
2. **Set up Python:** Use `actions/setup-python@v5` to set up a Python environment.
3. **Install OpenAI library:** Install `openai` Python package.
4. **Get current branch SHA:** Use `git rev-parse HEAD` to get the SHA of the `base_branch`.
5. **Construct prompt context:** Read the content of `target_files` and combine with the user-provided `prompt`.
6. **Call OpenAI Codex API:** Use a Python script to call the OpenAI API with the constructed prompt.
7. **Parse Codex response:** Extract the generated code/text from the Codex response.
8. **Create new branch:** Use GitHub API (via `gh` CLI or `actions/github-script`) to create a new branch from `base_branch`.
9. **Commit changes:** Apply the changes from Codex response to the files, commit them to the new branch.
10. **Create Pull Request:** Use GitHub API (via `gh` CLI or `actions/github-script`) to create a pull request from the new branch to `base_branch`.

### Tools/Libraries:
- `actions/checkout@v4`
- `actions/setup-python@v5`
- `openai` Python package
- `PyGithub` Python package (for GitHub API interactions, or use `actions/github-script`)
- `gh` CLI (pre-installed in GitHub Actions runners, useful for Git and PR operations)


