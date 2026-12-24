use std::env;
use std::fs::{self, File};
use std::io::{self, Read, Write};
use std::net::TcpStream;
use std::os::windows::process::CommandExt;
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::Mutex;
use std::thread;
use std::time::{Duration, Instant};

use tauri::{AppHandle, Manager};
use windows_sys::Win32::System::Threading::CREATE_NO_WINDOW;

use crate::job::Processes;

const PORT: u16 = 47860;
const POLL_INTERVAL: Duration = Duration::from_millis(250);
const HEALTH_TIMEOUT: Duration = Duration::from_secs(180);
const PORT_IN_USE: &str = "Port 47860 is used by another program. Close it and restart AI Store";
const UV_DOWNLOAD: &str =
    "https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip";

struct Resources {
    engine: PathBuf,
    catalog: PathBuf,
    ui: PathBuf,
}

impl Resources {
    fn resolve(app: &AppHandle) -> Result<Self, String> {
        let root = if cfg!(debug_assertions) {
            Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
        } else {
            app.path()
                .resource_dir()
                .map_err(|e| format!("Could not find the installed resources. {e}"))?
        };
        let engine = if cfg!(debug_assertions) {
            env::var_os("AISTORE_ENGINE_DIR").map_or_else(|| root.join("engine"), PathBuf::from)
        } else {
            root.join("engine")
        };
        let resources = Self {
            engine,
            catalog: root.join("catalog"),
            ui: root.join("app/dist"),
        };
        for file in [
            resources.engine.join("pyproject.toml"),
            resources.catalog.join("dist/catalog.json"),
            resources.ui.join("index.html"),
        ] {
            if !file.is_file() {
                return Err(format!(
                    "An AI Store resource is missing.\n{}",
                    file.display()
                ));
            }
        }
        Ok(resources)
    }
}

pub fn ensure_engine(app: &AppHandle, processes: &Mutex<Processes>) -> Result<(), String> {
    if check_port()? {
        return Ok(());
    }
    let resources = Resources::resolve(app)?;
    let home = app
        .path()
        .local_data_dir()
        .map_err(|e| format!("Could not find Local AppData. {e}"))?
        .join("AIStore");
    fs::create_dir_all(&home).map_err(|e| format!("Could not create {}. {e}", home.display()))?;
    let log_path = home.join("bootstrap.log");
    let mut log = File::options()
        .create(true)
        .append(true)
        .open(&log_path)
        .map_err(|e| format!("Could not open {}. {e}", log_path.display()))?;
    let _ = writeln!(log, "\nStarting AI Store (process {})", std::process::id());
    let venv = home.join("engine-venv");
    start_with_repair(processes, &resources, &home, &venv, &mut log)
        .map_err(|e| format!("{e}\n\nSetup log: {}", log_path.display()))
}

fn start_with_repair(
    processes: &Mutex<Processes>,
    resources: &Resources,
    home: &Path,
    venv: &Path,
    log: &mut File,
) -> Result<(), String> {
    for can_repair in [true, false] {
        let Err(error) = install_and_start(processes, resources, home, venv, log) else {
            break;
        };
        processes
            .lock()
            .unwrap()
            .reset()
            .map_err(|e| format!("{error}\nCould not stop the setup processes. {e}"))?;
        // With our own child processes stopped, any remaining listener is external.
        if check_port()? {
            break;
        }
        if !can_repair {
            return Err(error);
        }
        let _ = writeln!(
            log,
            "{error}\nResetting the Python environment and retrying."
        );
        match fs::remove_dir_all(venv) {
            Ok(()) => {}
            Err(e) if e.kind() == io::ErrorKind::NotFound => {}
            Err(e) => return Err(format!("Could not reset {}. {e}", venv.display())),
        }
    }
    Ok(())
}

fn install_and_start(
    processes: &Mutex<Processes>,
    resources: &Resources,
    home: &Path,
    venv: &Path,
    log: &File,
) -> Result<(), String> {
    let uv = ensure_uv(processes, home, log)?;
    let marker = venv.join(".aistore-ok");
    // A sync interrupted during an upgrade must leave the environment unmarked.
    match fs::remove_file(&marker) {
        Ok(()) => {}
        Err(e) if e.kind() == io::ErrorKind::NotFound => {}
        Err(e) => return Err(format!("Could not clear {}. {e}", marker.display())),
    }
    let mut sync = uv_command(&uv);
    sync.args(["sync", "--project"])
        .arg(&resources.engine)
        .args(["--python", "3.12", "--managed-python", "--no-editable"])
        // Same version number on every update: never reuse a cached build of the engine itself.
        .args(["--reinstall-package", "aistore-engine"])
        .env("UV_PROJECT_ENVIRONMENT", venv)
        // OneDrive / cloud folders reject the hardlinks uv uses by default (os error 396).
        .env("UV_LINK_MODE", "copy");
    if resources.engine.join("uv.lock").is_file() {
        sync.arg("--frozen");
    }
    run_setup(
        processes,
        &mut sync,
        log,
        "Installing the Python engine",
        Duration::from_secs(900),
    )?;

    // An engine may have appeared while the environment was being prepared.
    if check_port()? {
        return Ok(());
    }
    let mut path = vec![uv.parent().expect("uv has an absolute path").to_path_buf()];
    if let Some(existing) = env::var_os("PATH") {
        path.extend(env::split_paths(&existing));
    }
    let path = env::join_paths(path).map_err(|e| format!("Could not set the engine PATH. {e}"))?;
    let python = venv.join("Scripts/python.exe");
    let mut command = Command::new(&python);
    command
        .args(["-m", "aistore_engine", "serve", "--port", &PORT.to_string()])
        .current_dir(home)
        .env("AISTORE_CATALOG_DIR", &resources.catalog)
        .env("AISTORE_UI_DIR", &resources.ui)
        .env("AISTORE_ENGINE_PY", &python)
        .env("PATH", path);
    let mut child = spawn_logged(processes, &mut command, log)
        .map_err(|e| format!("Could not launch the Python engine. {e}"))?;

    let deadline = Instant::now() + HEALTH_TIMEOUT;
    loop {
        if let Some(status) = child
            .try_wait()
            .map_err(|e| format!("Could not check the engine process. {e}"))?
        {
            return Err(format!(
                "The Python engine exited during startup ({status})."
            ));
        }
        if engine_healthy() {
            return fs::write(&marker, [])
                .map_err(|e| format!("Could not write {}. {e}", marker.display()));
        }
        if Instant::now() >= deadline {
            return Err(
                "The Python engine did not pass its health check within 180 seconds.".into(),
            );
        }
        thread::sleep(POLL_INTERVAL);
    }
}

fn ensure_uv(processes: &Mutex<Processes>, home: &Path, log: &File) -> Result<PathBuf, String> {
    let bin = home.join("bin");
    let local = bin.join("uv.exe");
    if local.is_file() {
        return Ok(local);
    }
    if let Some(path) = env::var_os("PATH") {
        if let Some(uv) = env::split_paths(&path)
            .filter(|dir| dir.is_absolute())
            .map(|dir| dir.join("uv.exe"))
            .find(|uv| uv.is_file())
        {
            if supported_uv(&uv) {
                return Ok(uv);
            }
        }
    }

    fs::create_dir_all(&bin).map_err(|e| format!("Could not create {}. {e}", bin.display()))?;
    let system_root = env::var_os("SystemRoot").ok_or("Windows did not provide SystemRoot.")?;
    let mut download = Command::new(
        PathBuf::from(system_root).join("System32/WindowsPowerShell/v1.0/powershell.exe"),
    );
    download
        .args([
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            include_str!("install-uv.ps1"),
        ])
        .env("AISTORE_UV_URL", UV_DOWNLOAD)
        .env("AISTORE_UV_BIN", &bin);
    run_setup(
        processes,
        &mut download,
        log,
        "Downloading uv",
        Duration::from_secs(180),
    )?;
    if !local.is_file() {
        return Err("The uv download did not install uv.exe.".into());
    }
    Ok(local)
}

fn uv_command(uv: &Path) -> Command {
    let mut command = Command::new(uv);
    command.env("UV_NATIVE_TLS", "1");
    command
}

fn supported_uv(uv: &Path) -> bool {
    let Ok(output) = uv_command(uv)
        .arg("--version")
        .creation_flags(CREATE_NO_WINDOW)
        .output()
    else {
        return false;
    };
    if !output.status.success() {
        return false;
    }
    let Ok(stdout) = std::str::from_utf8(&output.stdout) else {
        return false;
    };
    let mut words = stdout.split_whitespace();
    words.next() == Some("uv")
        && words
            .next()
            .and_then(|version| semver::Version::parse(version).ok())
            .is_some_and(|version| version >= semver::Version::new(0, 9, 0))
}

fn run_setup(
    processes: &Mutex<Processes>,
    command: &mut Command,
    mut log: &File,
    stage: &str,
    timeout: Duration,
) -> Result<(), String> {
    let _ = writeln!(log, "{stage}");
    let mut child = spawn_logged(processes, command, log)
        .map_err(|e| format!("{stage} failed to start. {e}"))?;
    let deadline = Instant::now() + timeout;
    loop {
        match child.try_wait() {
            Ok(Some(status)) if status.success() => return Ok(()),
            Ok(Some(status)) => return Err(format!("{stage} failed ({status}).")),
            Ok(None) if Instant::now() < deadline => thread::sleep(POLL_INTERVAL),
            Ok(None) => {
                return Err(format!("{stage} timed out."));
            }
            Err(e) => return Err(format!("{stage} failed. {e}")),
        }
    }
}

fn spawn_logged(
    processes: &Mutex<Processes>,
    command: &mut Command,
    log: &File,
) -> io::Result<Child> {
    command
        .stdin(Stdio::null())
        .stdout(log.try_clone()?)
        .stderr(log.try_clone()?);
    processes.lock().unwrap().spawn(command)
}

pub fn engine_healthy() -> bool {
    matches!(probe_port(), Port::Healthy)
}

enum Port {
    Unavailable,
    Healthy,
    Occupied,
}

fn check_port() -> Result<bool, String> {
    match probe_port() {
        Port::Unavailable => Ok(false),
        Port::Healthy => Ok(true),
        Port::Occupied => Err(PORT_IN_USE.into()),
    }
}

fn probe_port() -> Port {
    let timeout = Duration::from_millis(400);
    let Ok(stream) = TcpStream::connect_timeout(&([127, 0, 0, 1], PORT).into(), timeout) else {
        return Port::Unavailable;
    };
    let Ok(response) = health_response(stream, timeout) else {
        return Port::Occupied;
    };
    let Some((headers, body)) = response.split_once("\r\n\r\n") else {
        return Port::Occupied;
    };
    if headers.split_whitespace().nth(1) == Some("200")
        && serde_json::from_str::<serde_json::Value>(body).is_ok_and(|json| json["ok"] == true)
    {
        Port::Healthy
    } else {
        Port::Occupied
    }
}

fn health_response(mut stream: TcpStream, timeout: Duration) -> io::Result<String> {
    stream.set_write_timeout(Some(timeout))?;
    stream.write_all(
        b"GET /api/health HTTP/1.0\r\nHost: 127.0.0.1:47860\r\nConnection: close\r\n\r\n",
    )?;
    let deadline = Instant::now() + timeout;
    let mut response = Vec::new();
    let mut buffer = [0; 1024];
    while response.len() < 8192 {
        let remaining = deadline.saturating_duration_since(Instant::now());
        if remaining.is_zero() {
            break;
        }
        stream.set_read_timeout(Some(remaining))?;
        let size = stream.read(&mut buffer)?;
        if size == 0 {
            return String::from_utf8(response).map_err(io::Error::other);
        }
        response.extend_from_slice(&buffer[..size]);
    }
    Err(io::Error::other("Incomplete health response"))
}
