#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod sidecar;
mod tray;

use sidecar::PythonSidecar;
use tray::AlphaTray;
use tauri::Manager;

#[tauri::command]
async fn get_app_state(_app: tauri::AppHandle) -> Result<String, String> {
    Ok("running".to_string())
}

#[tauri::command]
async fn send_command(app: tauri::AppHandle, command: String) -> Result<String, String> {
    let state = app.state::<AppState>();
    if let Some(ref sidecar) = state.sidecar {
        sidecar.send_command(&command).await.map_err(|e| e.to_string())
    } else {
        Err("Python sidecar not running".to_string())
    }
}

struct AppState {
    sidecar: Option<PythonSidecar>,
}

fn main() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .setup(|app| {
            let handle = app.handle().clone();

            let sidecar = PythonSidecar::new();
            let sidecar_clone = sidecar.clone();

            tauri::async_runtime::spawn(async move {
                sidecar_clone.start().await;
            });

            app.manage(AppState {
                sidecar: Some(sidecar),
            });

            let tray = AlphaTray::new(&handle);
            tray.setup();

            Ok(())
        })
        .invoke_handler(tauri::generate_handler![get_app_state, send_command])
        .run(tauri::generate_context!())
        .expect("error while running THE ALPHA");
}
