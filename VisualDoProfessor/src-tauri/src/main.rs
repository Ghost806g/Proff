#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::net::TcpStream;
use std::path::PathBuf;
use std::process::{Child, Command};
use std::sync::Mutex;
use std::time::Duration;
use tauri::Manager;

struct BackendSidecar(Mutex<Option<Child>>);

fn backend_ja_online() -> bool {
    TcpStream::connect_timeout(
        &"127.0.0.1:8000".parse().unwrap(),
        Duration::from_millis(350),
    )
    .is_ok()
}

fn iniciar_backend_python() -> Option<Child> {
    if backend_ja_online() {
        return None;
    }

    let raiz = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .and_then(|p| p.parent())
        .map(|p| p.to_path_buf())
        .unwrap_or_else(|| PathBuf::from("."));

    let python_venv = raiz.join(".venv").join("Scripts").join("python.exe");
    let python_cmd = if python_venv.exists() {
        python_venv.to_string_lossy().to_string()
    } else {
        "python".to_string()
    };

    Command::new(python_cmd)
        .current_dir(&raiz)
        .args([
            "-m",
            "uvicorn",
            "Cerebro.api:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
        ])
        .spawn()
        .ok()
}

fn main() {
    let child = iniciar_backend_python();

    tauri::Builder::default()
        .manage(BackendSidecar(Mutex::new(child)))
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::Destroyed = event {
                let state = window.state::<BackendSidecar>();
                let mut guard = state.0.lock().unwrap();
                if let Some(mut proc) = guard.take() {
                    let _ = proc.kill();
                }
            }
        })
        .run(tauri::generate_context!())
        .expect("Erro ao iniciar o aplicativo desktop Tauri do ProjetoProfessor");
}

