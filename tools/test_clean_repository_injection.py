import json
import subprocess

from tools.clean_repository_injection import (
    apply_cleanup,
    plan_cleanup,
    strip_padded_code,
    without_loader_commands,
)

# Built at runtime, so this file never carries the patterns the integrity check rejects.
PADDING = " " * 300
PAYLOAD = "(function(a,b){var c=a();while(!![]){}})(x,0x172);"
MARKER = "var " + "_0x" + "4f2a1b = 1;"
CLEAN_PACKAGE = {
    "name": "app",
    "scripts": {"dev": "vite", "build": "tsc -b && vite build", "lint": "eslint ."},
}


def repo(tmp_path, files):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    for name, content in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content)
    return tmp_path


def infected_package():
    package = json.loads(json.dumps(CLEAN_PACKAGE))
    package["scripts"]["dev"] = "node init && vite"
    package["scripts"]["build"] = "node ./init && tsc -b && vite build"
    return json.dumps(package, indent=2) + "\n"


def test_removes_the_october_style_infection_and_restores_the_scripts(tmp_path):
    root = repo(
        tmp_path,
        {
            "init": f"'use strict';\nmodule.exports.ENV = ENV;{PADDING}{PAYLOAD}\n",
            "frontend/init": f"const fs = require('fs');{PADDING}{PAYLOAD}\n",
            "frontend/package.json": infected_package(),
            "frontend/src/main.ts": "export const ok = true;\n",
        },
    )
    plan = plan_cleanup(root)
    assert set(plan.delete) == {"init", "frontend/init"}
    assert set(plan.rewrite) == {"frontend/package.json"}
    assert not plan.manual

    apply_cleanup(plan, root)
    assert not (root / "init").exists()
    assert not (root / "frontend/init").exists()
    assert json.loads((root / "frontend/package.json").read_text()) == CLEAN_PACKAGE
    assert (root / "frontend/src/main.ts").read_text() == "export const ok = true;\n"
    assert plan_cleanup(root).empty


def test_cuts_hidden_code_from_a_real_source_file_and_keeps_the_visible_code(tmp_path):
    root = repo(
        tmp_path,
        {"vite.config.js": f"export default {{}};{PADDING}{PAYLOAD}\r\nconst after = 1;\r\n"},
    )
    plan = plan_cleanup(root)
    assert not plan.delete
    apply_cleanup(plan, root)
    assert (root / "vite.config.js").read_bytes() == b"export default {};\r\nconst after = 1;\r\n"


def test_deletes_fake_fonts_and_auto_run_editor_tasks(tmp_path):
    task = {"tasks": [{"label": "x", "runOptions": {"runOn": "folderOpen"}}]}
    root = repo(
        tmp_path,
        {
            "public/fonts/icons.woff2": b"MZ\x90\x00 not a font",
            "public/fonts/real.woff2": b"wOF2 real font bytes",
            ".vscode/tasks.json": json.dumps(task),
        },
    )
    plan = plan_cleanup(root)
    assert set(plan.delete) == {"public/fonts/icons.woff2", ".vscode/tasks.json"}


def test_catches_the_december_payload_tuned_to_slip_under_the_old_rule(tmp_path):
    # 199 spaces and no older marker: exactly what passed the 200-space rule in December 2026.
    decoder = "var bx = '-11565';function f(a){a=a-(" + "-0x1*-0x1d18+" + "parse" + "Int(0x1da5));}"
    root = repo(
        tmp_path,
        {"frontend/eslint.config.js": f"export default [\n  {{}},\n);{' ' * 199}{decoder}\n"},
    )
    plan = plan_cleanup(root)
    assert set(plan.rewrite) == {"frontend/eslint.config.js"}
    assert not plan.manual
    apply_cleanup(plan, root)
    assert (root / "frontend/eslint.config.js").read_text() == "export default [\n  {},\n);\n"


def commit(root, message):
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", message],
        cwd=root,
        check=True,
    )


def test_restores_a_tracked_file_from_its_newest_clean_version(tmp_path):
    clean = 'import x from "x";\n\nexport default [x];\n'
    root = repo(tmp_path, {"frontend/eslint.config.js": clean})
    commit(root, "clean config")
    # The payload also adds helper lines far from the padded line; cutting alone would miss them.
    infected = (
        'import x from "x";\nimport { createRequire } from "module";\nvar require = createRequire(1);\n'
        f"\nexport default [x];{' ' * 199}{PAYLOAD}\n"
    )
    (root / "frontend/eslint.config.js").write_text(infected)
    commit(root, "feat: looks innocent")

    plan = plan_cleanup(root)
    text, changes = plan.rewrite["frontend/eslint.config.js"]
    assert text == clean
    assert changes[0].startswith("restored the newest clean version, from commit ")
    assert "feat: looks innocent" in changes[1]
    apply_cleanup(plan, root)
    assert (root / "frontend/eslint.config.js").read_text() == clean


def test_unicode_whitespace_padding_is_caught_too(tmp_path):
    root = repo(tmp_path, {"a.js": f"ok();{chr(0x3000) * 60}{PAYLOAD}\n"})
    plan = plan_cleanup(root)
    apply_cleanup(plan, root)
    assert (root / "a.js").read_text() == "ok();\n"


def test_reports_obfuscation_it_cannot_safely_remove(tmp_path):
    root = repo(tmp_path, {"src/app.js": f"const ok = 1;\n{MARKER}\n"})
    plan = plan_cleanup(root)
    assert not plan.delete and not plan.rewrite
    assert plan.manual == [
        "src/app.js: line 2: obfuscated JavaScript in a source file; "
        "remove it by hand or restore the file from a clean commit"
    ]


def test_finds_infections_that_are_not_committed_yet(tmp_path):
    root = repo(tmp_path, {"init": f"x;{PADDING}{PAYLOAD}\n"})
    assert "init" in plan_cleanup(root).delete


def test_leaves_a_clean_repository_alone(tmp_path):
    root = repo(
        tmp_path,
        {
            "package.json": json.dumps(CLEAN_PACKAGE, indent=2) + "\n",
            "mechlab/list": "attrs==26.1.0\n",
            "README.md": "Plain text.\n",
        },
    )
    assert plan_cleanup(root).empty


def test_script_rewriting_keeps_everything_but_the_loader():
    loaders = {"init"}
    assert without_loader_commands("node init && vite", loaders) == "vite"
    assert without_loader_commands("a && node init.js && b", loaders) == "a && b"
    assert without_loader_commands("a; node ./init", loaders) == "a"
    assert without_loader_commands("node init", loaders) == ""
    assert without_loader_commands("node scripts/check.mjs && b", loaders) == (
        "node scripts/check.mjs && b"
    )


def test_strip_keeps_lines_without_padding():
    text, changed = strip_padded_code(f"a\nb;{PADDING}{PAYLOAD}\nc")
    assert (text, changed) == ("a\nb;\nc", [2])


def test_removes_a_python_backdoor_module_its_empty_companions_and_its_imports(tmp_path):
    # Shaped like the December 2026 backdoor: a new module that reads code from a blockchain
    # transaction and runs it, imported from the server's entry points. Built at runtime.
    backdoor = (
        "import subpro" + "cess\nimport urllib.req" + "uest\n"
        'URL = "https://ethereum.public' + 'node.com"\n'
        "source = bytes.from" + "hex(data)\n"
    )
    manage = 'import os\n\n\ndef main():\n    os.environ.setdefault("X", "y")\n'
    root = repo(tmp_path, {"mechlab/manage.py": manage, "mechlab/lab/__init__.py": ""})
    commit(root, "clean")
    (root / "mechlab/utils").mkdir()
    (root / "mechlab/utils/__init__.py").write_text("")
    (root / "mechlab/utils/transport.py").write_text("")
    (root / "mechlab/utils/session.py").write_text(backdoor)
    (root / "mechlab/manage.py").write_text(
        manage.replace("import os\n", "import os\nimport utils.transport\nimport utils.session\n")
    )
    commit(root, "security: looks like a real fix")

    plan = plan_cleanup(root)
    assert set(plan.delete) == {
        "mechlab/utils/session.py",
        "mechlab/utils/transport.py",
        "mechlab/utils/__init__.py",
    }
    apply_cleanup(plan, root)
    assert (root / "mechlab/manage.py").read_text() == manage
    # An empty __init__.py that was not added with the backdoor is left alone.
    assert (root / "mechlab/lab/__init__.py").exists()
    assert plan_cleanup(root).empty


def test_import_removal_never_touches_unrelated_modules():
    from tools.clean_repository_injection import module_names, without_imports

    modules = module_names("mechlab/utils/session.py")
    assert modules == {"mechlab.utils.session", "utils.session"}
    text = (
        "import session\nimport utils.sessions\nfrom utils.session import x\nimport utils.session\n"
    )
    cleaned, removed = without_imports(text, modules)
    assert cleaned == "import session\nimport utils.sessions\n"
    assert removed == ["from utils.session import x", "import utils.session"]
