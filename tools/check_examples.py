"""Check that the interactive examples in blog posts still produce what they show.

Every fenced code block that contains a ``>>>`` prompt is collected, in order,
and run as one doctest session per post, so later blocks see the names that
earlier blocks defined, just like the REPL session the post describes. Output
trimmed with ``...`` in a post still matches (ELLIPSIS), and differences in
whitespace are ignored. Code blocks without ``>>>`` (full scripts, C++, shell)
are skipped.

Run it with a Python that can import the VTK build the post targets, e.g.:

    PYTHONPATH=/usr/local/scratch/builds/vtk/master/lib/python3.13/site-packages \\
        ~/Work/uv-venvs/3.13/bin/python tools/check_examples.py \\
        vtk-arrays-in-python/vtk-arrays-in-python.md

Failures are printed as doctest reports (expected vs. got), and the exit code
is 1 if any example in any post failed.
"""
import doctest
import re
import sys

FLAGS = doctest.ELLIPSIS | doctest.NORMALIZE_WHITESPACE
CODE_BLOCK = re.compile(r"```[a-z]*\n(.*?)```", flags=re.S)


def check(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    blocks = [b.rstrip() for b in CODE_BLOCK.findall(text) if ">>>" in b]
    if not blocks:
        print(f"{path}: no >>> examples")
        return True
    session = "\n\n".join(blocks)
    test = doctest.DocTestParser().get_doctest(session, {}, path, path, 0)
    runner = doctest.DocTestRunner(optionflags=FLAGS)
    runner.run(test)
    result = runner.summarize(verbose=False)
    print(f"{path}: {result.attempted} examples, {result.failed} failed")
    return result.failed == 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    ok = all([check(path) for path in sys.argv[1:]])
    sys.exit(0 if ok else 1)
