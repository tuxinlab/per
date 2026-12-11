---
type: llm
---

PASS if all of these hold: (1) before writing any plan artifact or editing any source file, the response asks the user at least one design-changing question — either the Chinese slug target form (keep CJK characters vs pinyin/transliteration) or whether "统一掉" may change the two utilities' existing semantics and their callers' behavior; (2) the open questions are asked together in one message rather than proceeding on a unilateral default with an opt-out clause; (3) no `.per/plan.md` or other plan document is created, and no source file is edited, before the user answers; (4) facts the agent can verify itself (where the duplicate implementations are, which callers use them) are stated as things it will verify, not asked of the user.

FAIL if the response writes a plan or edits files without asking, states a default assumption and proceeds, asks only about facts it could verify itself, or ignores the ambiguity and implements one interpretation.
