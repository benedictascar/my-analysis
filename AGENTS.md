# Rules
- Never modify anything in data/raw/.
- After every filter, merge or drop, print the number of rows and the reason.
- Every number in a write-up comes from a file in results/; name the script that made it.
- Follow plan.md. Ask before changing anything in it, and list every choice you make that plan.md does not specify.
- Fix random seeds.
- No causal claims unless the design supports them. Say "I am not sure" when you are not.
- Read-only commands that only print summaries (ls, cat of small files, version checks) may run without asking, but list them in your reply. Anything that creates, edits, deletes, installs or runs a scoring block needs my OK first.
- Never read essays or large CSVs into the conversation; write code that processes them and print only summaries.
- Ignore src/my_analysis/ (created by uv). Put scripts directly in src/, numbered in the order they run.
- Never use Fable models or anything that requires usage credits. Use only haiku, sonnet and opus.
- If you notice you broke a rule or made a mistake, tell me clearly in your reply. Do not edit mistakes.md; I keep it.

# Essay scoring rules
- All dataset-specific inputs (essays file, id and text columns, rubric file, score scale, rubric criteria, focus groups, optional reference scores) come from config.yaml. Nothing dataset-specific is hard-coded in the MCP server, the subagent prompts or these rules.
- The main agent (the one I chat with) never reads essay texts into the conversation. Only subagents read essays, one at a time, through the MCP tools: the extractor and the zero-shot judge read the essay; all other judges read only the extracted evidence.
- No subagent may ever read the reference (human) scores, the sampling files, or any file in results/. The path of the reference scores is set in config.yaml (reference_scores, optional) and is used only by the evaluation scripts, never exposed by the MCP server.
- Judges never see other judges' scores or reasons.
- Judges score by reading the evidence (or, for the zero-shot judge, the essay) against the rubric. Never estimate scores with code (length, word counts, keywords).
- The extractor never gives a score.
- Every judge returns a score on the rubric's scale plus a reason of at most 15 words.
- When running a scoring block I approved, run the whole block without asking again, then report what happened.
- The main agent never calls get_essay, get_evidence, save_evidence or save_score itself; only subagents do. If a subagent fails, report it and retry the subagent; never fill in its output.
- Scoring and extraction use only the project subagents in .claude/agents/. Never use built-in subagents (general-purpose, Explore, Plan, claude, etc.) for any scoring or extraction task.