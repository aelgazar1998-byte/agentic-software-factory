#!/usr/bin/env python3
"""test_roles — the role/model wiring, with no model call:
- factory/models.conf parses and carries every role
- every role has an agent card whose frontmatter `model:` matches its models.conf line
- the reviewer's command differs from the writer's (independence)
- the env overrides win in the right order: RUN_CLI_<ROLE> > RUN_CLI > models.conf > "claude -p"
- the role docs exist (factory/ROLES.md + factory/delegation/{claude,glm,openrouter,local}.md)
Everything expected is derived from models.conf itself — this file never names a model.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import run_line  # noqa: E402

ROLES = ("analyst", "writer", "brief-check", "reviewer", "tester")


def models_conf():
    """parse factory/models.conf the same way the runner does: role=<cli command>, # comments skipped."""
    conf = {}
    with open(os.path.join(ROOT, "factory", "models.conf"), encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            role, _, cmd = line.partition("=")
            conf[role.strip()] = cmd.strip()
    return conf


def frontmatter(role):
    path = os.path.join(ROOT, "factory", "agents", role + ".md")
    text = open(path, encoding="utf-8").read()
    parts = text.split("---", 2)
    return parts[1] if len(parts) == 3 else ""


class TestRoles(unittest.TestCase):
    def test_conf_parses_every_role(self):
        conf = models_conf()
        for r in ROLES:
            self.assertIn(r, conf, "models.conf has no line for role %s" % r)
            self.assertTrue(conf[r], "models.conf line for %s is empty" % r)

    def test_reviewer_command_differs_from_writer(self):
        conf = models_conf()
        self.assertNotEqual(conf["writer"], conf["reviewer"],
                            "the reviewer runs the writer's exact command — independence broken")

    def test_every_role_has_an_agent_card_with_matching_model(self):
        conf = models_conf()
        for r in ROLES:
            path = os.path.join(ROOT, "factory", "agents", r + ".md")
            self.assertTrue(os.path.isfile(path), "missing agent card: %s" % path)
            fm = frontmatter(r)
            self.assertIn("name: %s" % r, fm, "%s card frontmatter has no name line" % r)
            self.assertIn("tools:", fm, "%s card frontmatter has no tools line" % r)
            model = ""
            for line in fm.splitlines():
                if line.strip().startswith("model:"):
                    model = line.split(":", 1)[1].strip()
            self.assertTrue(model, "%s card frontmatter has no model: line" % r)
            self.assertIn(model, conf[r],
                          "%s card model %r is not in its models.conf line %r" % (r, model, conf[r]))

    def test_env_override_order(self):
        conf = models_conf()
        saved = {k: v for k, v in os.environ.items() if k == "RUN_CLI" or k.startswith("RUN_CLI_")}
        try:
            for k in list(saved):
                os.environ.pop(k, None)
            # 3) models.conf is the source when no env is set
            self.assertEqual(run_line.role_cli("writer"), conf["writer"],
                             "models.conf must be the default source for the writer")
            self.assertEqual(run_line.role_cli("reviewer"), conf["reviewer"],
                             "models.conf must be the default source for the reviewer")
            # 2) RUN_CLI overrides every role
            os.environ["RUN_CLI"] = "echo all-roles"
            self.assertEqual(run_line.role_cli("writer"), "echo all-roles", "RUN_CLI must override models.conf")
            self.assertEqual(run_line.role_cli("analyst"), "echo all-roles", "RUN_CLI must cover all roles")
            os.environ.pop("RUN_CLI")
            # 1) RUN_CLI_<ROLE> wins over everything, for its role only
            os.environ["RUN_CLI_WRITER"] = "echo writer-only"
            self.assertEqual(run_line.role_cli("writer"), "echo writer-only",
                             "RUN_CLI_WRITER must win over models.conf")
            self.assertEqual(run_line.role_cli("reviewer"), conf["reviewer"],
                             "RUN_CLI_WRITER must not touch other roles")
            self.assertEqual(run_line.role_cli("brief-check"), conf["brief-check"],
                             "dash names resolve: RUN_CLI_BRIEF_CHECK maps to brief-check")
            # fallback
            self.assertEqual(run_line.role_cli("no-such-role"), "claude -p",
                             "an unknown role falls back to the plain command")
        finally:
            for k in list(os.environ):
                if k == "RUN_CLI" or k.startswith("RUN_CLI_"):
                    os.environ.pop(k, None)
            os.environ.update(saved)

    def test_role_docs_exist(self):
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "factory", "ROLES.md")), "missing factory/ROLES.md")
        for d in ("claude", "glm", "openrouter", "local"):
            self.assertTrue(os.path.isfile(os.path.join(ROOT, "factory", "delegation", d + ".md")),
                            "missing delegation card: %s" % d)
        ro = open(os.path.join(ROOT, "factory", "ROLES.md"), encoding="utf-8").read()
        for word in ("orchestrator", "writer", "reviewer", "tester", "Delegation", "Fine-tuning", "models.conf"):
            self.assertIn(word, ro, "factory/ROLES.md does not mention %s" % word)

    def test_runner_resolves_every_role_and_logs_cli(self):
        src = open(os.path.join(ROOT, "tools", "run_line.py"), encoding="utf-8").read()
        self.assertIn("RUN_CLI_", src, "the runner has no per-role env override")
        # the roles the runner actually spawns as processes (brief-check is a conf role the
        # coordinator runs in-session; analyst/writer/reviewer/tester each get their own process)
        for r in ("analyst", "writer", "reviewer", "tester"):
            self.assertIn('role_cli("%s")' % r, src, "the runner never resolves the %s role" % r)
        self.assertIn('e["cli"]', src, "the runner does not record the resolved command in the log")


if __name__ == "__main__":
    unittest.main()
