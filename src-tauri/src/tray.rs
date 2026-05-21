use tauri::Manager;
use tauri::tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent};
use tauri::menu::{Menu, MenuItem};

pub struct AlphaTray {
    app: tauri::AppHandle,
}

impl AlphaTray {
    pub fn new(app: &tauri::AppHandle) -> Self {
        Self { app: app.clone() }
    }

    pub fn setup(&self) {
        let show_item = MenuItem::with_id(&self.app, "show", "Show Window", true, None::<&str>)
            .expect("Failed to create menu item");
        let quit_item = MenuItem::with_id(&self.app, "quit", "Quit", true, None::<&str>)
            .expect("Failed to create menu item");

        let menu = Menu::with_items(&self.app, &[&show_item, &quit_item])
            .expect("Failed to create menu");

        let _tray = TrayIconBuilder::new()
            .menu(&menu)
            .on_menu_event(|app, event| {
                match event.id.as_ref() {
                    "show" => {
                        if let Some(window) = app.get_webview_window("main") {
                            let _ = window.show();
                            let _ = window.set_focus();
                        }
                    }
                    "quit" => {
                        app.exit(0);
                    }
                    _ => {}
                }
            })
            .on_tray_icon_event(|tray, event| {
                if let TrayIconEvent::Click {
                    button: MouseButton::Left,
                    button_state: MouseButtonState::Up,
                    ..
                } = event
                {
                    let app = tray.app_handle();
                    if let Some(window) = app.get_webview_window("main") {
                        let _ = window.show();
                        let _ = window.set_focus();
                    }
                }
            })
            .build(&self.app)
            .expect("Failed to build tray icon");
    }
}
