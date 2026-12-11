# Start here (morning of Day 1)

You rested, so this is the whole plan for Day 1 in order. Plan on 5 to 6 hours, plus 2 DSA problems.

## Your files
- `docs/playbook.md`: the full day-by-day guide with prompts. Open Day 1 first.
- `docs/handoff.md`: the whole project in one file. Paste it into any AI tool.
- `docs/design.md`: the design (goal, services, data model, API, failure cases).
- `CLAUDE.md`, `GEMINI.md`, `AGENTS.md`: the same rules for whichever coding tool you use.
- `docs/checklist-offline.html` and `docs/playbook-offline.html`: the colorful pages. Open them in a browser.
- Online versions (private to you): checklist https://claude.ai/artifact/NVoE1vbH8BT4yS8kD3E5SX and playbook https://claude.ai/artifact/BJrDDEuyubMMR1zJ6N74c9

## Day 1, in this order
1. **10 minutes:** look up each coding tool's current free limits (Claude Code, Antigravity, Gemini CLI, Cursor) and fill the relay table in `docs/playbook.md`, Part A.
2. **Install:** Git, Python 3.11 or newer, VS Code, Docker Desktop (enable WSL2 on Windows). Run `docker run hello-world`.
3. **Ollama:** install it, run `ollama pull llama3.2:3b`, then `ollama run llama3.2:3b "Say hi"`. In another terminal run `nvidia-smi` and note the VRAM use.
4. **Repo:** create an empty GitHub repo named `research-verifier`, clone it, and copy this folder's contents into it. Run `git add -A && git commit -m "day 1: starter kit"`.
5. **Choose your documents:** pick the PDF you will verify claims against (for example the SRM AP handbook) and save it in `data/` (git ignores it).
6. **Golden set:** write 10 claims in `golden_set.csv` (columns: id, claim, label, source, in_docs). Mix true, false and not-in-the-document claims, and note the page that proves each label.
7. **Diagram:** draw the architecture in Excalidraw or Mermaid from `docs/design.md` and save it in `docs/`.
8. **LEARNINGS.md:** write 5 lines about Docker and Ollama in your own words.
9. **Commit.**
10. **DSA:** 2 problems (arrays and hashing).

## First message to any coding agent
```
Read CLAUDE.md and docs/design.md first.
Goal: <one sentence>.
Plan first: list the files you will create or change and the steps. Do not write code until I say go.
Keep it simple. Do not add features I did not ask for.
```

## Rules
- Plan, build one small piece, run it, read the diff, explain it back, commit.
- When a tool hits its limit: ask it to update the Status section of CLAUDE.md, commit, then open the next tool and say "Read CLAUDE.md and docs/design.md. Continue from the Status section. Plan first."
- Never commit `.env`, API keys or private documents.
- Only write numbers you measured.
