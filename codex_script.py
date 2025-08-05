#!/usr/bin/env python3
"""
Codex Action Script

This script leverages OpenAI's Codex API to execute prompts on a codebase,
create branches, and open pull requests.
"""

import os
import sys
import json
import glob
import subprocess
from datetime import datetime
from github import Github
import openai

def get_env_var(name, required=True):
    """Get environment variable with error handling."""
    value = os.getenv(name)
    if required and not value:
        print(f"Error: Environment variable {name} is required but not set.")
        sys.exit(1)
    return value

def read_files(target_files):
    """Read the content of target files based on glob pattern."""
    files_content = {}
    
    if target_files == '**/*':
        # Default: read all text files in the repository
        patterns = ['*.py', '*.js', '*.ts', '*.jsx', '*.tsx', '*.java', '*.c', '*.cpp', '*.h', '*.hpp', '*.cs', '*.php', '*.rb', '*.go', '*.rs', '*.swift', '*.kt', '*.scala', '*.sh', '*.md', '*.txt', '*.yml', '*.yaml', '*.json', '*.xml', '*.html', '*.css', '*.scss', '*.less']
        file_paths = []
        for pattern in patterns:
            file_paths.extend(glob.glob(pattern, recursive=True))
    else:
        # Use the provided pattern
        file_paths = glob.glob(target_files, recursive=True)
    
    for file_path in file_paths:
        if os.path.isfile(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    files_content[file_path] = f.read()
            except (UnicodeDecodeError, PermissionError):
                # Skip binary files or files we can't read
                continue
    
    return files_content

def construct_prompt(user_prompt, files_content):
    """Construct the full prompt for Codex."""
    context = "Here is the current codebase:\n\n"
    
    for file_path, content in files_content.items():
        context += f"File: {file_path}\n"
        context += f"```\n{content}\n```\n\n"
    
    full_prompt = f"{context}\nUser Request: {user_prompt}\n\nPlease provide the necessary code changes or new files to fulfill this request. Format your response as a JSON object with the following structure:\n{{\n  \"changes\": [\n    {{\n      \"file\": \"path/to/file\",\n      \"action\": \"create|modify|delete\",\n      \"content\": \"file content (for create/modify actions)\"\n    }}\n  ],\n  \"summary\": \"Brief summary of changes made\"\n}}"
    
    return full_prompt

def call_codex_api(prompt, model):
    """Call the OpenAI Codex API."""
    try:
        client = openai.OpenAI()
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a helpful coding assistant. Respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=4000,
            temperature=0.1
        )
        
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error calling Codex API: {e}")
        sys.exit(1)

def parse_codex_response(response):
    """Parse the Codex response JSON."""
    try:
        # Try to extract JSON from the response
        if response.startswith('```json'):
            response = response[7:]
        if response.endswith('```'):
            response = response[:-3]
        
        return json.loads(response)
    except json.JSONDecodeError as e:
        print(f"Error parsing Codex response as JSON: {e}")
        print(f"Response was: {response}")
        sys.exit(1)

def apply_changes(changes):
    """Apply the changes to the filesystem."""
    for change in changes:
        file_path = change['file']
        action = change['action']
        
        if action == 'create' or action == 'modify':
            # Ensure directory exists
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(change['content'])
            
            print(f"{'Created' if action == 'create' else 'Modified'}: {file_path}")
        
        elif action == 'delete':
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"Deleted: {file_path}")

def create_branch_and_pr(github_token, base_branch, new_branch_prefix, pr_title, pr_body, summary):
    """Create a new branch and pull request."""
    try:
        # Get repository information
        repo_name = os.getenv('GITHUB_REPOSITORY')
        if not repo_name:
            print("Error: GITHUB_REPOSITORY environment variable not set.")
            sys.exit(1)
        
        # Initialize GitHub client
        g = Github(github_token)
        repo = g.get_repo(repo_name)
        
        # Generate unique branch name
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        new_branch_name = f"{new_branch_prefix}{timestamp}"
        
        # Get the base branch reference
        base_ref = repo.get_git_ref(f"heads/{base_branch}")
        base_sha = base_ref.object.sha
        
        # Create new branch
        repo.create_git_ref(ref=f"refs/heads/{new_branch_name}", sha=base_sha)
        print(f"Created branch: {new_branch_name}")
        
        # Stage and commit changes
        subprocess.run(['git', 'config', 'user.name', 'Codex Action'], check=True)
        subprocess.run(['git', 'config', 'user.email', 'codex-action@users.noreply.github.com'], check=True)
        subprocess.run(['git', 'checkout', new_branch_name], check=True)
        subprocess.run(['git', 'add', '.'], check=True)
        
        commit_message = f"Codex changes: {summary}"
        subprocess.run(['git', 'commit', '-m', commit_message], check=True)
        subprocess.run(['git', 'push', 'origin', new_branch_name], check=True)
        
        # Create pull request
        pr_body_full = f"{pr_body}\n\n**Summary of changes:** {summary}\n\n*This pull request was automatically created by Codex Action.*"
        
        pr = repo.create_pull(
            title=pr_title,
            body=pr_body_full,
            head=new_branch_name,
            base=base_branch
        )
        
        print(f"Created pull request: {pr.html_url}")
        
        # Set outputs for GitHub Actions
        with open(os.getenv('GITHUB_OUTPUT', '/dev/null'), 'a') as f:
            f.write(f"new_branch_name={new_branch_name}\n")
            f.write(f"pull_request_url={pr.html_url}\n")
        
        return new_branch_name, pr.html_url
        
    except Exception as e:
        print(f"Error creating branch and PR: {e}")
        sys.exit(1)

def main():
    """Main function."""
    print("Starting Codex Action...")
    
    # Get environment variables
    openai_api_key = get_env_var('OPENAI_API_KEY')
    codex_model = get_env_var('CODEX_MODEL')
    user_prompt = get_env_var('PROMPT')
    base_branch = get_env_var('BASE_BRANCH', required=False) or 'main'
    new_branch_prefix = get_env_var('NEW_BRANCH_PREFIX', required=False) or 'codex-'
    pr_title = get_env_var('PR_TITLE')
    pr_body = get_env_var('PR_BODY', required=False) or 'Automated changes by Codex Action.'
    target_files = get_env_var('TARGET_FILES', required=False) or '**/*'
    github_token = get_env_var('GITHUB_TOKEN')
    
    # Set OpenAI API key
    openai.api_key = openai_api_key
    
    print("Reading target files...")
    files_content = read_files(target_files)
    print(f"Read {len(files_content)} files")
    
    print("Constructing prompt...")
    full_prompt = construct_prompt(user_prompt, files_content)
    
    print(f"Calling Codex API with model: {codex_model}")
    response = call_codex_api(full_prompt, codex_model)
    
    print("Parsing Codex response...")
    parsed_response = parse_codex_response(response)
    
    changes = parsed_response.get('changes', [])
    summary = parsed_response.get('summary', 'No summary provided')
    
    print(f"Applying {len(changes)} changes...")
    apply_changes(changes)
    
    print("Creating branch and pull request...")
    branch_name, pr_url = create_branch_and_pr(
        github_token, base_branch, new_branch_prefix, pr_title, pr_body, summary
    )
    
    print(f"✅ Codex Action completed successfully!")
    print(f"Branch: {branch_name}")
    print(f"Pull Request: {pr_url}")

if __name__ == "__main__":
    main()

