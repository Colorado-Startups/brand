#!/usr/bin/env python3
"""fibo_budget.py: the guard on Bria's FIBO 2 Free plan (decision 35).

  reserve N   add N calls to this month in art/fibo-calls.yaml, or exit 1 if the
              month would pass the limit (1,950 of the 2,000 free calls)
  release N [YYYY-MM]  return N unused calls to the given (or current) month in
              art/fibo-calls.yaml and shared worktree state under the common lock
  check       exit 1 if any month in the ledger is over the limit
  reserve-bria N  add N hosted calls to art/bria-credit.yaml, or exit 1 past its cap
              ($6.00 of Bria's $7.00 free credit; Bria bills the card at $0, decision 42)
  --self-test

Run `reserve` before every FIBO batch; commit the ledger with the batch's PR.
"""
import contextlib, datetime, fcntl, json, os, re, subprocess, sys, tempfile

LEDGER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "fibo-calls.yaml")
CREDIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "bria-credit.yaml")


def _resolve_lock_path(target_path):
    """Return a lock file shared across sibling git worktrees when inside a repo."""
    real_target = os.path.realpath(target_path)
    base = os.path.basename(real_target)
    override = os.environ.get("FIBO_BUDGET_LOCK_DIR")
    if override:
        return os.path.join(override, f"fibo-budget-{base}.lock")
    target_dir = os.path.dirname(real_target)
    try:
        common = subprocess.run(
            ["git", "-C", target_dir, "rev-parse", "--git-common-dir"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except FileNotFoundError:
        return os.path.join(target_dir, f".{base}.lock")
    if common.returncode == 128:
        return os.path.join(target_dir, f".{base}.lock")
    if common.returncode != 0 or not common.stdout.strip():
        raise RuntimeError(f"git rev-parse --git-common-dir failed ({common.returncode}): {common.stderr.strip()}")
    common_dir = common.stdout.strip()
    if not os.path.isabs(common_dir):
        common_dir = os.path.join(target_dir, common_dir)
    common_dir = os.path.realpath(common_dir)
    top = subprocess.run(
        ["git", "-C", target_dir, "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        timeout=5,
        check=False,
    )
    if top.returncode == 128:
        return os.path.join(target_dir, f".{base}.lock")
    if top.returncode != 0 or not top.stdout.strip():
        raise RuntimeError(f"git rev-parse --show-toplevel failed ({top.returncode}): {top.stderr.strip()}")
    top_dir = os.path.realpath(top.stdout.strip())
    if os.path.commonpath([top_dir, real_target]) == top_dir:
        return os.path.join(common_dir, f"fibo-budget-{base}.lock")
    return os.path.join(target_dir, f".{base}.lock")


@contextlib.contextmanager
def _file_lock(lock_path):
    os.makedirs(os.path.dirname(os.path.abspath(lock_path)), exist_ok=True)
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def _atomic_write(path, content):
    target = os.path.realpath(path)
    directory = os.path.dirname(target)
    try:
        existing_mode = os.stat(target).st_mode & 0o777
    except OSError:
        existing_mode = None
    fd, tmp_path = tempfile.mkstemp(prefix=".fibo_budget_", dir=directory)
    f = None
    try:
        if existing_mode is not None:
            os.fchmod(fd, existing_mode)
        f = os.fdopen(fd, "w")
        with f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, target)
    except BaseException:
        if f is None:
            try:
                os.close(fd)
            except OSError:
                pass
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def _shared_state_path(lock_path):
    return f"{os.path.abspath(lock_path)}.state.json"


def _load_shared_state(state_path):
    if not os.path.isfile(state_path):
        return {}
    with open(state_path) as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"corrupt fibo_budget state file (expected JSON object): {state_path}")
    return data


def _save_shared_state(state_path, data):
    _atomic_write(state_path, json.dumps(data, sort_keys=True) + "\n")


def _read_state_entry(shared, key, ledger_val):
    """Merge tracked ledger_val with shared state record {used, ledger_high}.

    If ledger_val exceeds ledger_high, a remote/manual bump landed (e.g. git pull),
    so raise used to max(used, ledger_val) and advance ledger_high. Otherwise honor
    the shared used value so sibling reservations and releases stay authoritative.
    """
    rec = shared.get(key)
    if rec is None:
        return ledger_val, ledger_val
    if (
        not isinstance(rec, dict)
        or type(rec.get("used")) is not int
        or type(rec.get("ledger_high")) is not int
        or rec["used"] < 0
        or rec["ledger_high"] < 0
    ):
        raise ValueError(f"corrupt fibo_budget state entry for {key!r}: {rec!r}")
    if ledger_val > rec["ledger_high"]:
        return max(rec["used"], ledger_val), ledger_val
    return rec["used"], rec["ledger_high"]


def load(path):
    with open(path) as f:
        text = f.read()
    limit = int(re.search(r"^limit:\s*(\d+)", text, re.M).group(1))
    months = json.loads(re.search(r"^months:\s*(\{.*\})\s*$", text, re.M).group(1))
    return text, limit, months


def save(path, text, months):
    updated = re.sub(r"^months:.*$", "months: " + json.dumps(months, sort_keys=True), text, flags=re.M)
    _atomic_write(path, updated)


def _commit_ledger_and_state(path, original_text, new_ledger_text, state_path, shared):
    _atomic_write(path, new_ledger_text)
    try:
        _save_shared_state(state_path, shared)
    except BaseException:
        _atomic_write(path, original_text)
        raise


def reserve(path, n, month):
    lock_path = _resolve_lock_path(path)
    state_path = _shared_state_path(lock_path)
    with _file_lock(lock_path):
        text, limit, months = load(path)
        shared = _load_shared_state(state_path)
        used, ledger_high = _read_state_entry(shared, month, months.get(month, 0))
        if used + n > limit:
            print(f"fibo_budget: refused: {month} has {used}, +{n} passes {limit}")
            return 1
        new_used = used + n
        months[month] = new_used
        shared[month] = {"used": new_used, "ledger_high": max(ledger_high, new_used)}
        new_text = re.sub(r"^months:.*$", "months: " + json.dumps(months, sort_keys=True), text, flags=re.M)
        _commit_ledger_and_state(path, text, new_text, state_path, shared)
        print(f"fibo_budget: {month} {used} -> {new_used} of {limit}")
        return 0


def release(path, n, month):
    lock_path = _resolve_lock_path(path)
    state_path = _shared_state_path(lock_path)
    with _file_lock(lock_path):
        text, limit, months = load(path)
        shared = _load_shared_state(state_path)
        used, ledger_high = _read_state_entry(shared, month, months.get(month, 0))
        new_used = max(0, used - n)
        months[month] = new_used
        shared[month] = {"used": new_used, "ledger_high": max(ledger_high, used)}
        new_text = re.sub(r"^months:.*$", "months: " + json.dumps(months, sort_keys=True), text, flags=re.M)
        _commit_ledger_and_state(path, text, new_text, state_path, shared)
        print(f"fibo_budget: {month} {used} -> {new_used} of {limit} (released {used - new_used})")
        return 0


def reserve_bria(path, n):
    lock_path = _resolve_lock_path(path)
    state_path = _shared_state_path(lock_path)
    with _file_lock(lock_path):
        with open(path) as f:
            text = f.read()
        cap, price, spent = (int(re.search(rf"^{k}:\s*(\d+)", text, re.M).group(1)) for k in ("cap_mills", "price_mills", "spent_mills"))
        shared = _load_shared_state(state_path)
        effective_spent, ledger_high = _read_state_entry(shared, "spent_mills", spent)
        if effective_spent + n * price > cap:
            print(f"fibo_budget: refused: Bria credit spent ${effective_spent / 1000:.3f}, +{n} calls passes ${cap / 1000:.2f}")
            return 1
        new_spent = effective_spent + n * price
        shared["spent_mills"] = {"used": new_spent, "ledger_high": max(ledger_high, new_spent)}
        new_text = re.sub(r"^spent_mills:.*$", f"spent_mills: {new_spent}", text, flags=re.M)
        _commit_ledger_and_state(path, text, new_text, state_path, shared)
        print(f"fibo_budget: Bria credit ${effective_spent / 1000:.3f} -> ${new_spent / 1000:.3f} of ${cap / 1000:.2f}")
        return 0


def check(path):
    _, limit, months = load(path)
    over = {m: c for m, c in months.items() if c > limit}
    print(f"fibo_budget: {len(over)} month(s) over {limit}")
    return 1 if over else 0


def self_test():
    saved_override = os.environ.pop("FIBO_BUDGET_LOCK_DIR", None)
    try:
        with tempfile.TemporaryDirectory() as td:
            ledger = os.path.join(td, "fibo-calls.yaml")
            with open(ledger, "w") as f:
                f.write("limit: 10\nmonths: {}\n")
            assert reserve(ledger, 6, "2026-11") == 0
            assert reserve(ledger, 5, "2026-11") == 1, "passed the limit"
            assert reserve(ledger, 4, "2026-11") == 0 and check(ledger) == 0

            credit = os.path.join(td, "bria-credit.yaml")
            with open(credit, "w") as f:
                f.write("cap_mills: 100\nprice_mills: 32\nspent_mills: 0\n")
            assert reserve_bria(credit, 3) == 0, "3 calls fit in $0.10"
            assert reserve_bria(credit, 1) == 1, "the fourth call passes the cap"

            race_ledger = os.path.join(td, "race.yaml")
            with open(race_ledger, "w") as f:
                f.write("limit: 5\nmonths: {}\n")
            script = os.path.abspath(__file__)
            procs = [
                subprocess.Popen(
                    [sys.executable, "-I", "-c",
                     f"import sys; sys.path.insert(0, {os.path.dirname(script)!r}); "
                     f"import fibo_budget; sys.exit(fibo_budget.reserve({race_ledger!r}, 1, '2026-12'))"],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                for _ in range(6)
            ]
            codes = [p.wait(timeout=15) for p in procs]
            assert codes.count(0) == 5 and codes.count(1) == 1, f"unexpected race exit codes: {codes}"
            _, _, race_months = load(race_ledger)
            assert race_months.get("2026-12") == 5 and check(race_ledger) == 0, f"unexpected count: {race_months}"

            # Cross-worktree lock resolution and shared high-water count test.
            main_repo = os.path.join(td, "repo")
            wt_repo = os.path.join(td, "repo-wt")
            os.makedirs(os.path.join(main_repo, "art"), exist_ok=True)
            subprocess.run(["git", "init", "-q", main_repo], check=True)
            subprocess.run(["git", "-C", main_repo, "config", "user.email", "test@example.invalid"], check=True)
            subprocess.run(["git", "-C", main_repo, "config", "user.name", "test"], check=True)
            main_ledger = os.path.join(main_repo, "art", "fibo-calls.yaml")
            with open(main_ledger, "w") as f:
                f.write("limit: 10\nmonths: {}\n")
            subprocess.run(["git", "-C", main_repo, "add", "art/fibo-calls.yaml"], check=True)
            subprocess.run(["git", "-C", main_repo, "commit", "-qm", "init"], check=True)
            subprocess.run(["git", "-C", main_repo, "worktree", "add", "-q", wt_repo, "-b", "wt-branch"], check=True)
            wt_ledger = os.path.join(wt_repo, "art", "fibo-calls.yaml")
            lock_main = os.path.realpath(_resolve_lock_path(main_ledger))
            lock_wt = os.path.realpath(_resolve_lock_path(wt_ledger))
            assert lock_main == lock_wt, f"worktree locks differ: {lock_main} vs {lock_wt}"
            common_git = os.path.realpath(os.path.join(main_repo, ".git"))
            assert os.path.commonpath([common_git, lock_main]) == common_git, f"lock outside common git dir: {lock_main}"
            assert reserve(main_ledger, 7, "2026-12") == 0
            assert reserve(wt_ledger, 5, "2026-12") == 1, "sibling worktree double-booked calls"
            assert release(wt_ledger, 2, "2026-12") == 0
            assert reserve(main_ledger, 5, "2026-12") == 0
            assert reserve(wt_ledger, 1, "2026-12") == 1

            # Upstream git pull / manual ledger bump test (must not fail open).
            pull_ledger = os.path.join(td, "pull.yaml")
            with open(pull_ledger, "w") as f:
                f.write("limit: 1950\nmonths: {\"2026-12\": 10}\n")
            assert reserve(pull_ledger, 5, "2026-12") == 0
            with open(pull_ledger, "w") as f:
                f.write("limit: 1950\nmonths: {\"2026-12\": 1900}\n")
            assert reserve(pull_ledger, 100, "2026-12") == 1, "overwrote upstream bump"
            assert reserve(pull_ledger, 50, "2026-12") == 0
            assert load(pull_ledger)[2]["2026-12"] == 1950

            # Failed ledger write must not consume shared budget.
            ro_dir = os.path.join(td, "ro")
            os.makedirs(ro_dir, exist_ok=True)
            ro_ledger = os.path.join(ro_dir, "fibo-calls.yaml")
            with open(ro_ledger, "w") as f:
                f.write("limit: 10\nmonths: {\"2026-12\": 0}\n")
            orig_lock_dir = os.environ.get("FIBO_BUDGET_LOCK_DIR")
            os.environ["FIBO_BUDGET_LOCK_DIR"] = os.path.join(td, "locks")
            try:
                os.chmod(ro_dir, 0o555)
                failed = False
                try:
                    reserve(ro_ledger, 10, "2026-12")
                except OSError:
                    failed = True
                finally:
                    os.chmod(ro_dir, 0o755)
                assert failed, "expected OSError on read-only ledger dir"
                assert reserve(ro_ledger, 10, "2026-12") == 0, "failed write consumed shared budget"
            finally:
                if orig_lock_dir is None:
                    os.environ.pop("FIBO_BUDGET_LOCK_DIR", None)
                else:
                    os.environ["FIBO_BUDGET_LOCK_DIR"] = orig_lock_dir
    finally:
        if saved_override is not None:
            os.environ["FIBO_BUDGET_LOCK_DIR"] = saved_override
    print("fibo_budget self-test: pass")
    return 0


def main(a):
    if a == ["--self-test"]:
        return self_test()
    if a == ["check"]:
        return check(LEDGER)
    if len(a) == 2 and a[0] == "reserve" and a[1].isdigit():
        return reserve(LEDGER, int(a[1]), datetime.date.today().strftime("%Y-%m"))
    if len(a) == 2 and a[0] == "release" and a[1].isdigit():
        return release(LEDGER, int(a[1]), datetime.date.today().strftime("%Y-%m"))
    if (
        len(a) == 3
        and a[0] == "release"
        and a[1].isdigit()
        and re.fullmatch(r"(?!0000)[0-9]{4}-(?:0[1-9]|1[0-2])", a[2])
    ):
        return release(LEDGER, int(a[1]), a[2])
    if len(a) == 2 and a[0] == "reserve-bria" and a[1].isdigit():
        return reserve_bria(CREDIT, int(a[1]))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
