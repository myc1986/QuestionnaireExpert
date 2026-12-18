"""Package the two development-only published executables and checksum."""
import argparse
import hashlib
import shutil
import stat
import zipfile
from pathlib import Path

RIDS = {"linux-x64", "linux-arm64", "win-x64", "win-arm64", "osx-x64", "osx-arm64"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--rid", choices=sorted(RIDS), required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    suffix = ".exe" if args.rid.startswith("win-") else ""
    launchers = (args.stage / "server" / ("Expert.Server" + suffix),
                 args.stage / "questionnaire" / ("Expert.Questionnaire" + suffix))
    if not all(p.is_file() for p in launchers):
        raise SystemExit("Missing published apphost")
    archive = args.output / f"expert-demo-{args.rid}.zip"
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(args.stage.rglob("*")):
            if path.is_symlink():
                raise SystemExit("Symlink in published payload")
            if path.is_file():
                relative = path.relative_to(args.stage).as_posix()
                info = zipfile.ZipInfo.from_file(path, relative)
                if path in launchers and not suffix:
                    info.external_attr = (stat.S_IFREG | 0o700) << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                with path.open("rb") as source, z.open(info, "w") as target:
                    shutil.copyfileobj(source, target)
    with archive.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    archive.with_suffix(".sha256").write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
    here = Path(__file__).parent
    shutil.copyfile(here / "install.py", args.output / "install.py")
    shutil.copyfile(here.parent / "docs" / "fr" / "distribution.md", args.output / "INSTALLATION.md")

if __name__ == "__main__":
    main()
