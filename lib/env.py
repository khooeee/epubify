"""Read settings from a .env file."""


def read_env(path):
    """Return {name: value} from NAME=value lines, empty if no file."""
    if not path.exists():
        return {}
    settings = {}
    for line in path.read_text().splitlines():
        name, equals, value = line.partition("=")
        if equals and not name.lstrip().startswith("#"):
            settings[name.strip()] = value.strip().strip("'\"")
    return settings
