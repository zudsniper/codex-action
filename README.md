# Codex Action for GitHub

## Overview

This GitHub Action leverages OpenAI's powerful Codex API models (codex-1 and codex-1-mini) to automate code generation, refactoring, bug fixing, and other code-related tasks directly within your GitHub workflows. It allows you to execute a natural language prompt against your codebase, receive AI-generated code changes, and then automatically create a new branch and a pull request with these changes.

## Features

- **AI-Powered Code Generation:** Utilize OpenAI Codex to generate, modify, or analyze code based on your prompts.
- **Automated Branching:** Automatically creates a new Git branch for the proposed changes.
- **Automated Pull Request Creation:** Opens a pull request with the AI-generated changes, ready for review.
- **Configurable:** Customize the Codex model, prompt, target files, branch naming, and pull request details.

## How it Works

The action performs the following steps:

1.  **Checks out your repository:** Fetches your codebase to provide context to the AI.
2.  **Reads specified files:** Gathers the content of relevant files (or the entire repository) to form the context for the Codex API.
3.  **Calls OpenAI Codex API:** Sends your prompt and the codebase context to the chosen Codex model.
4.  **Parses AI Response:** Interprets the AI's response, expecting a JSON format detailing file changes (create, modify, delete).
5.  **Applies Changes:** Modifies your local repository based on the AI's instructions.
6.  **Creates New Branch:** Generates a new Git branch from your specified base branch.
7.  **Commits Changes:** Commits the AI-generated changes to the new branch.
8.  **Pushes Branch:** Pushes the new branch to your GitHub repository.
9.  **Creates Pull Request:** Opens a pull request from the new branch to your base branch, including a summary of the AI's changes.

## Usage

To use the Codex Action in your workflow, you need to add a step to your `.github/workflows/your_workflow.yml` file. Below is a basic example:

```yaml
name: Run Codex Action

on:
  workflow_dispatch:
    inputs:
      prompt:
        description: 'The prompt for Codex (e.g., "Add a new function to calculate Fibonacci sequence").'
        required: true
      pr_title:
        description: 'Title for the pull request.'
        required: true

jobs:
  codex_job:
    runs-on: ubuntu-latest
    permissions:
      contents: write # Required to push branches and create PRs
      pull-requests: write # Required to create PRs

    steps:
      - name: Codex Action
        uses: zudsniper/codex-action@main # Use the action from this repository
        with:
          openai_api_key: ${{ secrets.OPENAI_API_KEY }}
          codex_model: "codex-1" # or "codex-1-mini"
          prompt: ${{ github.event.inputs.prompt }}
          pr_title: ${{ github.event.inputs.pr_title }}
          # Optional inputs:
          # base_branch: "main"
          # new_branch_prefix: "codex-feature-"
          # pr_body: "Automated code generation by Codex."
          # target_files: "src/**/*.py,tests/**/*.py"
```

### Inputs

| Input Name          | Description                                                                                             | Required | Default Value           |
| :------------------ | :------------------------------------------------------------------------------------------------------ | :------- | :---------------------- |
| `openai_api_key`    | Your OpenAI API key. Store this as a GitHub Secret.                                                     | Yes      |                         |
| `codex_model`       | The Codex model to use (e.g., `codex-1`, `codex-1-mini`).                                               | Yes      |                         |
| `prompt`            | The natural language prompt to execute on the codebase.                                                 | Yes      |                         |
| `base_branch`       | The base branch from which the new branch will be created.                                              | No       | `main`                  |
| `new_branch_prefix` | A prefix for the new branch name. The full branch name will be `prefix-timestamp`.                      | No       | `codex-`                |
| `pr_title`          | The title for the pull request that will be created.                                                    | Yes      |                         |
| `pr_body`           | The body/description for the pull request.                                                              | No       | `Automated changes by Codex Action.` |
| `target_files`      | A glob pattern or comma-separated list of files to include in the prompt context. E.g., `src/**/*.js,*.ts`. | No       | `**/*` (all files)      |

### Outputs

| Output Name        | Description                                |
| :----------------- | :----------------------------------------- |
| `new_branch_name`  | The name of the newly created branch.      |
| `pull_request_url` | The URL of the created pull request.       |

## Permissions

For the action to function correctly, your workflow token needs the following permissions:

```yaml
permissions:
  contents: write # Required to push branches and create PRs
  pull-requests: write # Required to create PRs
```

## OpenAI API Key

You must add your OpenAI API key as a GitHub Secret in your repository settings. Name the secret `OPENAI_API_KEY`.

1.  Go to your repository on GitHub.
2.  Click on `Settings`.
3.  In the left sidebar, click on `Secrets and variables` > `Actions`.
4.  Click on `New repository secret`.
5.  For `Name`, enter `OPENAI_API_KEY`.
6.  For `Secret`, paste your OpenAI API key.
7.  Click `Add secret`.

## Development

### Local Testing

While direct local testing of GitHub Actions can be complex, you can test the `codex_script.py` independently:

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/zudsniper/codex-action.git
    cd codex-action
    ```
2.  **Install dependencies:**
    ```bash
    pip install openai PyGithub
    ```
3.  **Set environment variables:**
    ```bash
    export OPENAI_API_KEY="YOUR_OPENAI_API_KEY"
    export CODEX_MODEL="codex-1-mini"
    export PROMPT="Refactor the main function to be more modular."
    export PR_TITLE="Refactor: Modularize main function"
    export GITHUB_REPOSITORY="your-username/your-repo" # e.g., zudsniper/codex-action
    export GITHUB_TOKEN="YOUR_GITHUB_PAT" # A PAT with repo scope
    # Optional:
    # export BASE_BRANCH="main"
    # export NEW_BRANCH_PREFIX="test-codex-"
    # export PR_BODY="Automated test refactor."
    # export TARGET_FILES="*.py"
    ```
4.  **Run the script:**
    ```bash
    python codex_script.py
    ```

This will attempt to run the script, call the OpenAI API, and interact with your specified GitHub repository. Ensure you have a test repository set up for this.

## Contributing

Contributions are welcome! Please feel free to open issues or submit pull requests.

