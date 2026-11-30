"""Poll the configured production workflow while the local Studio server runs."""

from datetime import datetime, timezone
from http.client import HTTPException
from threading import Event, Thread
from urllib.error import HTTPError

import sync_github_progress as github

RUNS = 5
ATTEMPTS = 3
POLL_SECONDS = 60
IMPORT_ERRORS = (
    OSError,
    HTTPException,
    ValueError,
    TypeError,
    KeyError,
    AttributeError,
)


class ProductionWatch:
    def __init__(self, root, repository):
        if not github.valid_repository(repository):
            raise ValueError("expected a GitHub repository in OWNER/REPO form")
        self.root = root
        self.repository = repository
        self.completed = set()
        self.status = "Hosted sync is checking for production runs."
        self._stopped = Event()

    def poll(self, get=github.github_json, fetch_attempt=github.fetch):
        failed = False
        recent = set()
        try:
            page = get(
                self.repository,
                f"workflows/production.yml/runs?branch=main&per_page={RUNS}",
            )
            runs = page["workflow_runs"]
            if not isinstance(runs, list) or len(runs) > RUNS:
                raise ValueError("invalid recent run list")
            for run in runs:
                run_id, last = run["id"], run["run_attempt"]
                if (
                    type(run_id) is not int
                    or type(last) is not int
                    or not (0 < run_id < 10**18 and 0 < last < 10000)
                ):
                    raise ValueError("invalid workflow run")
                for attempt in range(last, max(0, last - ATTEMPTS), -1):
                    key = (run_id, attempt)
                    recent.add(key)
                    if key in self.completed or self._stopped.is_set():
                        continue
                    try:
                        payload = fetch_attempt(self.repository, run_id, attempt)
                        entries = github.select(
                            payload, self.repository, run_id, attempt
                        )
                        github.save_selection(self.root, entries)
                        if (
                            payload["run"]["status"] == "completed"
                            and all(
                                step["status"] == "completed"
                                for job in payload["jobs"]["jobs"]
                                if job["name"] == "release"
                                for step in job["steps"]
                            )
                            and (
                                payload["jobs"]["jobs"]
                                or payload["run"].get("conclusion") == "cancelled"
                            )
                        ):
                            self.completed.add(key)
                    except IMPORT_ERRORS:
                        failed = True
            self.completed.intersection_update(recent)
        except HTTPError as error:
            if error.code in {401, 403, 404}:
                self.status = (
                    f"Hosted sync needs Actions read access to {self.repository} "
                    f"(HTTP {error.code}). Check the repository and token."
                )
                return
            failed = True
        except IMPORT_ERRORS:
            failed = True

        if failed:
            self.status = "Hosted sync could not read all production results. Retrying in one minute."
        else:
            checked = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
            self.status = f"Hosted sync checked {self.repository} at {checked}."

    def start(self):
        def worker():
            while not self._stopped.is_set():
                self.poll()
                self._stopped.wait(POLL_SECONDS)

        Thread(target=worker, name="studio-github-reader", daemon=True).start()

    def stop(self):
        self._stopped.set()
