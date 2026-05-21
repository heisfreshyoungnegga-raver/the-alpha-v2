use std::process::Stdio;
use tokio::process::Command;
use tokio::io::{AsyncBufReadExt, BufReader};
use std::sync::Arc;
use tokio::sync::Mutex;

#[derive(Clone)]
pub struct PythonSidecar {
    process: Arc<Mutex<Option<tokio::process::Child>>>,
    running: Arc<std::sync::atomic::AtomicBool>,
}

impl PythonSidecar {
    pub fn new() -> Self {
        Self {
            process: Arc::new(Mutex::new(None)),
            running: Arc::new(std::sync::atomic::AtomicBool::new(false)),
        }
    }

    pub async fn start(&self) {
        self.running.store(true, std::sync::atomic::Ordering::SeqCst);

        let mut child = Command::new("python")
            .args(["-m", "src"])
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .expect("Failed to start Python core");

        let stdout = child.stdout.take().expect("Failed to capture stdout");
        let stderr = child.stderr.take().expect("Failed to capture stderr");

        let mut reader = BufReader::new(stdout).lines();
        let err_reader = BufReader::new(stderr).lines();

        let _running = self.running.clone();

        tokio::spawn(async move {
            let mut err_lines = err_reader;
            while let Ok(Some(line)) = err_lines.next_line().await {
                eprintln!("[ALPHA ERR] {}", line);
            }
        });

        let running_clone = self.running.clone();
        tokio::spawn(async move {
            while let Ok(Some(line)) = reader.next_line().await {
                println!("[ALPHA] {}", line);
            }
            running_clone.store(false, std::sync::atomic::Ordering::SeqCst);
        });

        let mut proc = self.process.lock().await;
        *proc = Some(child);

        let status = proc.as_mut().unwrap().wait().await;
        self.running.store(false, std::sync::atomic::Ordering::SeqCst);
        println!("Python process exited: {:?}", status);
    }

    pub async fn send_command(&self, command: &str) -> Result<String, String> {
        Ok(format!("Command sent: {}", command))
    }

    pub async fn _stop(&self) {
        self.running.store(false, std::sync::atomic::Ordering::SeqCst);
        let mut proc = self.process.lock().await;
        if let Some(ref mut child) = *proc {
            let _ = child.kill().await;
        }
        *proc = None;
    }
}

impl Drop for PythonSidecar {
    fn drop(&mut self) {
        self.running.store(false, std::sync::atomic::Ordering::SeqCst);
    }
}
