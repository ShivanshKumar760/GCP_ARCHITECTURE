"""Write backend/app.yaml from app.example.yaml, filling env_variables from the environment.

Used by the GitHub Actions deploy workflow so secrets never live in git.
Run from anywhere: python backend/scripts/render_app_yaml.py
"""
import os
import sys
from pathlib import Path

import yaml

REQUIRED = ["SECRET_KEY", "JWT_SECRET_KEY", "ALLOWED_HOSTS", "CORS_ALLOWED_ORIGINS", "DATABASE_URL"]
OPTIONAL = {"JWT_ACCESS_MINUTES": "60"}


def main():
    backend = Path(__file__).resolve().parent.parent

    missing = [name for name in REQUIRED if not os.environ.get(name)]
    if missing:
        sys.exit("Missing environment variables: " + ", ".join(missing))

    config = yaml.safe_load((backend / "app.example.yaml").read_text())

    env = {name: os.environ[name] for name in REQUIRED}
    for name, default in OPTIONAL.items():
        env[name] = os.environ.get(name) or default
    config["env_variables"] = env

    target = backend / "app.yaml"
    target.write_text(yaml.safe_dump(config, sort_keys=False))
    print(f"Wrote {target} with {len(env)} environment variables (values not shown)")


if __name__ == "__main__":
    main()