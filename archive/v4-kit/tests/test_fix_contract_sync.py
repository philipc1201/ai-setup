"""Philip 2026-09-10: two working rules that only lived in one platform's private memory are moved into the shared contract.

Both come from the U03 pilot. Neither is a kit defect; both are cross-platform working rules, so the only place they
bind Claude and Codex at once (the dispatching and reviewing brains; Cursor reads only its pasted User Rule and the repo AGENTS.md) is templates/GLOBAL-AGENTS.md, which install.planned_writes puts at
<state>/global/AGENTS.md and ~/.codex/AGENTS.md from the same bytes.
"""
import unittest
from engine.core import read_text
from engine.install import ROOT, planned_writes

CONTRACT = 'templates/GLOBAL-AGENTS.md'

# Protected tokens, not mirror assertions: each names the behaviour that failed in the pilot, so a future
# rewrite that drops the rule fails here instead of silently regressing.
NAMED_SKILLS = ['actually reads', 'active phase', 'working directory', 'absolute', 'role it plays', 'remediation']
SEEN_RENDERED = ['rendered view', 'pinned SHA', 'real user action', 'sticky']


class ContractCarriesPilotRules(unittest.TestCase):
    def test_dispatch_must_name_approved_skills_by_path_and_role(self):
        text = read_text(ROOT / CONTRACT)
        for token in NAMED_SKILLS:
            self.assertIn(token, text, CONTRACT + ' lost the named-skills dispatch rule: ' + token)

    def test_visual_claims_require_an_actual_rendered_view(self):
        text = read_text(ROOT / CONTRACT)
        for token in SEEN_RENDERED:
            self.assertIn(token, text, CONTRACT + ' lost the seen-the-page rule: ' + token)

    def test_both_rules_reach_codex_and_the_shared_global_from_the_same_bytes(self):
        """The rules are worthless if only Claude's copy carries them; assert the PLANNED bytes for both targets match.
        planned_writes builds in memory and writes nothing; this does not test apply, managed conflicts or native loading."""
        writes = {p.as_posix(): data for p, data in planned_writes(ROOT / 'nonexistent-home', ROOT / 'nonexistent-state')}
        shared = [v for k, v in writes.items() if k.endswith('/global/AGENTS.md')]
        codex = [v for k, v in writes.items() if k.endswith('/.codex/AGENTS.md')]
        self.assertEqual(1, len(shared), 'expected exactly one shared global contract write')
        self.assertEqual(1, len(codex), 'expected exactly one Codex contract write')
        self.assertEqual(shared[0], codex[0], 'Codex and the shared global contract must be byte-identical')
        for token in NAMED_SKILLS + SEEN_RENDERED:
            self.assertIn(token.encode(), codex[0], 'rule did not reach the Codex copy: ' + token)


    def test_handoff_skill_carries_the_same_rule_and_names_no_fixed_reviewer(self):
        """Handoffs are written by following this skill, so the rule must live here too (Codex 3.1.7 review, finding 4)."""
        text = read_text(ROOT / 'skills/cross-platform-handoff/SKILL.md')
        for token in ['path the receiver can open', 'role it plays', 'remediation', 'reviewer named by the bundle']:
            self.assertIn(token, text, 'cross-platform-handoff lost: ' + token)
        self.assertNotIn('Codex reviews fixed SHA', text, 'reviewer is named by the bundle, not hard-coded')


    def test_cursor_facing_templates_repeat_both_rules(self):
        """3.1.10 (Philip, B1): Cursor reads only the repo AGENTS.md and its pasted User Rules, never the home contract, so both
        rules are repeated there. Tokens again, not mirrors; the Cantonese User Rule gets its own tokens."""
        project = read_text(ROOT / 'templates/PROJECT-AGENTS.md')
        for token in ['path the receiver can open', 'role it plays', 'remediation', 'rendered view', 'real user action', 'sticky', "writer's own QA"]:
            self.assertIn(token, project, 'PROJECT-AGENTS.md lost: ' + token)
        rule = read_text(ROOT / 'templates/CURSOR-USER-RULE.txt')
        for token in ['絕對路徑', '角色', 'active phase', 'remediation', 'render', '真人', 'sticky', 'writer自己QA']:
            self.assertIn(token, rule, 'CURSOR-USER-RULE.txt lost: ' + token)


    def test_opening_is_an_approach_conversation_not_a_size_judgement(self):
        """3.1.14 (Philip): every project, every new phase and any task with more than one reasonable approach opens with options +
        one recommendation + Philip's considerations + a joint decision; no silent big/small triage anywhere the brain or Cursor reads."""
        for rel, tokens in [('templates/GLOBAL-AGENTS.md', ['approach conversation', 'one recommendation', "Philip's considerations", 'decided together', 'more than one reasonable approach']),
                            ('templates/PROJECT-AGENTS.md', ['approach conversation', 'one recommendation', 'joint decision', 'judgement of task size']),
                            ('skills/capability-router/SKILL.md', ['one recommendation', 'never chosen silently']),
                            ('skills/project-kickoff/SKILL.md', ['approach conversation', 'joint']),
                            ('templates/CURSOR-USER-RULE.txt', ['傾定做法', '一個推薦', '共同決定'])]:
            text = read_text(ROOT / rel)
            for token in tokens:
                self.assertIn(token, text, rel + ' lost: ' + token)
        self.assertNotIn('substantial or ambiguous', read_text(ROOT / 'templates/GLOBAL-AGENTS.md'))
        self.assertNotIn('小任務可single-primary', read_text(ROOT / 'templates/CURSOR-USER-RULE.txt'))


if __name__ == '__main__':
    unittest.main()
