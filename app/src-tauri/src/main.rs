#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod bootstrap;
mod job;

use std::sync::Mutex;

use tauri::{http, Manager, RunEvent, WebviewUrl, WebviewWindowBuilder};

const ENGINE_URL: &str = "http://127.0.0.1:47860/";

#[derive(Default)]
struct Startup {
    processes: Mutex<job::Processes>,
    error: Mutex<Option<String>>,
}

fn status_page(error: Option<&str>) -> String {
    let (title, description) = match error {
        Some(error) => (
            "AI Store couldn't start",
            format!("{error}\n\nIf setup cannot download dependencies, check your internet connection or proxy (HTTPS_PROXY). Close and reopen AI Store to try again.")
                .replace('&', "&amp;")
                .replace('<', "&lt;")
                .replace('>', "&gt;"),
        ),
        None => (
            "Setting up AI Store (first run, ~1 min)…",
            "The first setup downloads Python and the engine dependencies.".into(),
        ),
    };
    format!(
        r#"<!DOCTYPE html>
<html lang="en">
<meta charset="utf-8">
<title>AI Store</title>
<style>
  html {{ color-scheme: light dark; }}
  body {{ font: 1rem/1.5 system-ui, sans-serif; display: grid; place-items: center; min-height: 100vh; margin: 0; }}
  main {{ max-width: 42rem; padding: 2rem; }}
  p {{ white-space: pre-wrap; overflow-wrap: anywhere; }}
</style>
<main><h1>{title}</h1><p>{description}</p></main>
</html>"#
    )
}

fn main() {
    let app = tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_single_instance::init(|app, _, _| {
            if let Some(window) = app.get_webview_window("main") {
                let _ = window.unminimize();
                let _ = window.show();
                let _ = window.set_focus();
            }
        }))
        .manage(Startup::default())
        .register_uri_scheme_protocol("aistore-setup", |ctx, _| {
            let state = ctx.app_handle().state::<Startup>();
            let error = state.error.lock().unwrap();
            http::Response::builder()
                .header(http::header::CONTENT_TYPE, "text/html; charset=utf-8")
                .header(http::header::CACHE_CONTROL, "no-store")
                .body(status_page(error.as_deref()).into_bytes())
                .unwrap()
        })
        .setup(|app| {
            let reuse_engine = bootstrap::engine_healthy();
            let initial_url = if reuse_engine {
                WebviewUrl::External(ENGINE_URL.parse().unwrap())
            } else {
                WebviewUrl::CustomProtocol("aistore-setup://localhost/".parse().unwrap())
            };
            let window = WebviewWindowBuilder::new(app, "main", initial_url)
                .title("AI Store")
                .inner_size(1320.0, 860.0)
                .min_inner_size(960.0, 640.0)
                .build()?;

            if reuse_engine {
                return Ok(());
            }
            let handle = app.handle().clone();
            std::thread::spawn(move || {
                let state = handle.state::<Startup>();
                let result = bootstrap::ensure_engine(&handle, &state.processes).and_then(|()| {
                    window
                        .navigate(ENGINE_URL.parse().unwrap())
                        .map_err(|e| e.to_string())
                });
                if let Err(error) = result {
                    state.processes.lock().unwrap().stop();
                    *state.error.lock().unwrap() = Some(error);
                    // WebView2 exposes registered custom protocols on an HTTP origin.
                    let _ =
                        window.navigate("http://aistore-setup.localhost/error".parse().unwrap());
                }
            });
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building AI Store");

    app.run(|handle, event| {
        if let RunEvent::Exit = event {
            handle.state::<Startup>().processes.lock().unwrap().stop();
        }
    });
}
