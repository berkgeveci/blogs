"""Make a post's images from the views its examples build.

Runs the ``>>>`` examples of a post the same way ``check_examples.py`` does (one
session, in order) and saves screenshots of views along the way. Where a
screenshot is taken is marked in the post with an HTML comment, which doesn't
show when the post is rendered:

    <!-- snapshot view=volume.png -->

The screenshot is taken when the session reaches the comment, so an image can
show a view as it was at that point in the post, not only at the end. Several
``name=file`` pairs can go in one comment. Pairs given on the command line are
taken after the last example:

    PYTHONPATH=<vtk build>/lib/python3.13/site-packages:tools/hide_views \\
        ~/Work/uv-venvs/3.13/bin/python tools/snapshot_views.py \\
        vtk-views-3-volumes/vtk-views-3-volumes.md [view=final.png ...]

Images are written to the post's ``images/`` directory at the view's size;
``--magnification 2`` doubles it (but text overlays don't scale with it yet).
Put ``tools/hide_views`` on PYTHONPATH so no windows open, and run it from a
scratch directory if the examples write files of their own.
"""
import doctest
import os
import re
import sys

# A fenced code block with >>> examples, or a snapshot comment.
PIECES = re.compile(r"```[a-z]*\n(.*?)```|<!--\s*snapshot\s+(.*?)-->", flags=re.S)
FLAGS = doctest.ELLIPSIS | doctest.NORMALIZE_WHITESPACE


MAGNIFICATION = 1


def _snapshot(globs, pairs, images):
    for pair in pairs:
        name, filename = pair.split("=", 1)
        view = globs[name]
        view.exporter.magnification = MAGNIFICATION
        out = os.path.join(images, filename)
        view.exporter.SaveScreenshot(out)
        print(f"{name} -> {out}")


def main(path, requests):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    images = os.path.join(os.path.dirname(os.path.abspath(path)), "images")
    os.makedirs(images, exist_ok=True)
    globs = {}
    runner = doctest.DocTestRunner(optionflags=FLAGS)
    parser = doctest.DocTestParser()
    for i, match in enumerate(PIECES.finditer(text)):
        block, snapshot = match.groups()
        if block is not None:
            if ">>>" not in block:
                continue
            test = parser.get_doctest(block.rstrip(), globs, f"{path}[{i}]", path, 0)
            runner.run(test, out=lambda s: None, clear_globs=False)
            # DocTest works on a copy of the globals; carry them to the next block.
            globs = test.globs
        else:
            _snapshot(globs, snapshot.split(), images)
    _snapshot(globs, requests, images)
    if runner.failures:
        print(f"{runner.failures} example(s) failed; run check_examples.py for details")
    return runner.failures == 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--magnification"]:
        MAGNIFICATION = int(args[1])
        args = args[2:]
    sys.exit(0 if main(args[0], args[1:]) else 1)
