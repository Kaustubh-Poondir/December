import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CONFIG_PATH = PROJECT_ROOT / "configs" / "settings.json"

PROFILE_PATH = (
    PROJECT_ROOT
    / "december"
    / "personality"
    / "profile.json"
)

class Config:

    def __init__(self):
        self.settings = self._load_json(CONFIG_PATH)
        self.profile = self._load_json(PROFILE_PATH)

    @staticmethod
    def _load_json(path: Path) -> dict:

        if not path.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {path}"
            )

        with path.open("r", encoding="utf-8-sig") as file:
            return json.load(file)

    @property
    def assistant(self):
        return self.settings["assistant"]

    @property
    def ollama(self):
        return self.settings["ollama"]

    @property
    def intelligence(self):
        return self.settings["intelligence"]

    @property
    def personality(self):
        return self.profile["personality"]

    @property
    def conversation(self):
        return self.settings["conversation"]

    @property
    def logging(self):
        return self.settings["logging"]