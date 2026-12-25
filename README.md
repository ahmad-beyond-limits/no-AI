# no-AI

no-AI is a ChatGPT skills plugin for understanding and editing writing in the context of a conversation. It includes `understand-context` for analysis without rewriting and `edit-in-context` for revisions grounded in the writer's material.

The plugin package is at the repository root. Its manifest is [`plugin.json`](plugin.json); its two skills are in [`skills/`](skills/). The GitHub marketplace catalog is [`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json).

## Give this repository to Plugin Creator

Paste this into a ChatGPT conversation with **@plugin-creator**:

> Create a personal ChatGPT plugin from https://github.com/ahmad-beyond-limits/no-AI.git. Read the repository files. It is already a complete plugin: use the root `plugin.json`, `.codex-plugin/plugin.json`, `skills/`, and `assets/` exactly as supplied. Package those files and guide me through installing the resulting plugin. Do not rewrite the skill instructions, scripts, references, metadata, or icon. If you cannot access the repository, tell me to attach its ZIP rather than recreating the files from the README.

Plugin Creator needs access to the repository contents. If it cannot open GitHub in that conversation, download the repository ZIP and attach it with the same instruction. Ask it to show the packaged file list before installation so you can check that both skills and their supporting files are present.

## Install in ChatGPT

If you manage a ChatGPT workspace, open **Admin Console → Plugins → Add → Import marketplace**. Enter `https://github.com/ahmad-beyond-limits/no-AI` as the source, leave **Path** empty, and import. Review the imported plugin's installation policy so workspace members can install it. GitHub marketplace sync can then pick up later repository updates.

For a local ChatGPT desktop or Codex setup that supports Git marketplaces, add this repository as a plugin marketplace with `codex plugin marketplace add ahmad-beyond-limits/no-AI`, then open the Plugins Directory and install **no-AI** from that marketplace.

If marketplace import is unavailable, download this repository, create a ZIP with `plugin.json`, `skills/`, and `assets/` at the archive root, then use **Plugins → Add ZIP file** in ChatGPT web if that option is available to your account.

Sharing this URL in a normal chat gives ChatGPT information about the plugin. It does not grant installation rights or automatically install it. Installation depends on the ChatGPT surface and workspace permissions.
