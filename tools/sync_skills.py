# Copy the skills from .agents/skills/ (the master copy: Antigravity and Codex read it) to .claude/skills/
# (Claude Code reads it). Run it after you change a SKILL.md.
# From ytb-edit-kit's tools/sync_skills.py idea by Mo (MIT).
import pathlib, shutil
root = pathlib.Path(__file__).resolve().parent.parent
src, dst = root / ".agents" / "skills", root / ".claude" / "skills"
if dst.exists(): shutil.rmtree(dst)
shutil.copytree(src, dst)
print(f"copied {len(list(src.iterdir()))} skills to {dst}")
