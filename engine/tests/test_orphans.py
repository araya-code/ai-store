"""backends.kill_orphans: stop leftover model servers only when their engine is gone."""

import psutil
import pytest

from aistore_engine import backends, paths


class FakeProc:
    def __init__(self, pid, name, exe, ppid, created=100.0):
        self.info = {"pid": pid, "name": name, "exe": exe, "ppid": ppid, "create_time": created}
        self.killed = False

    def kill(self):
        self.killed = True


class FakeParent:
    def __init__(self, created):
        self._created = created

    def is_running(self):
        return True

    def create_time(self):
        return self._created


@pytest.fixture
def procs(monkeypatch):
    rt = str(paths.RUNTIMES.resolve() / "llamacpp" / "vulkan")  # psutil reports real (long) paths
    ps = {
        "orphan": FakeProc(1, "llama-server.exe", rt + "\\llama-server.exe", ppid=900),
        "owned": FakeProc(2, "sd-cli.exe", rt + "\\sd-cli.exe", ppid=901),
        "reused_pid": FakeProc(3, "llama-server.exe", rt + "\\llama-server.exe", ppid=902),
        "foreign": FakeProc(4, "llama-server.exe", "C:\\other\\llama-server.exe", ppid=900),
        "other_name": FakeProc(5, "python.exe", rt + "\\python.exe", ppid=900),
        "music": FakeProc(6, "audiocpp_cli.exe", rt + "\\audiocpp_cli.exe", ppid=900),
    }
    parents = {901: FakeParent(50.0), 902: FakeParent(200.0)}  # 902 started after the child: pid reused

    def fake_process(pid):
        if pid in parents:
            return parents[pid]
        raise psutil.NoSuchProcess(pid)

    monkeypatch.setattr(psutil, "process_iter", lambda attrs=None: list(ps.values()))
    monkeypatch.setattr(psutil, "Process", fake_process)
    return ps


def test_kills_only_orphaned_servers_from_our_runtimes(procs):
    killed = backends.kill_orphans()
    assert sorted(killed) == [1, 3, 6]
    assert procs["orphan"].killed and procs["reused_pid"].killed
    assert not procs["owned"].killed, "a server whose engine is alive must keep running"
    assert not procs["foreign"].killed, "never touch programs outside AI Store's runtimes folder"
    assert not procs["other_name"].killed
