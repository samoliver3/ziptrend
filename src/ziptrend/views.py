"""Local, dataset-scoped analysis presets. Observation rows never enter the database."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3


def database():
    directory = Path(os.environ.get("ZIPTREND_HOME", Path.home() / ".ziptrend"))
    return directory / "views.sqlite3"


def saved_views(source):
    path = database()
    if not path.exists():
        return {}
    with closing(sqlite3.connect(path)) as db:
        return {name: json.loads(settings) for name, settings in db.execute(
            "SELECT name, settings FROM views WHERE source=? ORDER BY name COLLATE NOCASE", (source,))}


def save_view(source, name, settings):
    path = database()
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS views (source TEXT, name TEXT, settings TEXT, PRIMARY KEY(source, name))")
        db.execute("INSERT OR REPLACE INTO views VALUES (?, ?, ?)", (source, name, json.dumps(settings)))
