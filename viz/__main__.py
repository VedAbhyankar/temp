"""python3 -m viz [--preset KEY] [--run] [--gpu3d] [--screenshot PATH]

Opens the sandbox. --preset loads a preset by key (BALL_DROP, CHASE, ...);
--run runs it to its stop; --screenshot renders the window to a PNG file and
exits, which works offscreen (QT_QPA_PLATFORM=offscreen). Every run logs to
logs/sandbox.log (DEBUG and above, rotated at 5 MB) and to the console (INFO).
"""

import argparse
import logging
import logging.handlers
import sys
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parents[1] / "logs" / "sandbox.log"


def configure_logging():
    LOG_FILE.parent.mkdir(exist_ok=True)
    root = logging.getLogger()
    root.setLevel(logging.DEBUG)
    style = logging.Formatter("%(asctime)s %(levelname)-8s %(name)s: %(message)s")
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(style)
    record = logging.handlers.RotatingFileHandler(LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=3)
    record.setLevel(logging.DEBUG)
    record.setFormatter(style)
    root.addHandler(console)
    root.addHandler(record)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python3 -m viz", description="The Tier 0 sandbox.")
    parser.add_argument("--preset", help="load a preset by key, e.g. BALL_DROP")
    parser.add_argument("--program", help="open a scene-language program (FILE.scene) and run it here")
    parser.add_argument("--world", help="open a linked artifact (FILE.world) here")
    parser.add_argument("--gpu3d", action="store_true", help="open the GPU 3D view beside the solid view (prototype)")
    parser.add_argument("--run", action="store_true", help="run the scene to its stop")
    parser.add_argument("--screenshot", help="render the window to this PNG file and exit")
    args, qt_args = parser.parse_known_args(argv)

    configure_logging()
    from PySide6.QtWidgets import QApplication

    from viz.app import SandboxWindow

    from viz.chrome.paper import use_paper

    app = QApplication([sys.argv[0], *qt_args])
    use_paper(app)
    if not args.screenshot:  # a click never waits on a run
        SandboxWindow.previews_in_background()
    window = SandboxWindow()
    window.resize(1600, 980)
    if args.preset:
        window.load_preset(args.preset)
    if args.program:
        window.open_program(args.program)
    if args.world:
        window.open_world(args.world)
    if args.run:
        window.run_to_stop()
    window.show()
    if args.gpu3d:
        window.open_gpu3d()
    if args.screenshot:
        app.processEvents()
        window.grab().save(args.screenshot)
        return 0
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
