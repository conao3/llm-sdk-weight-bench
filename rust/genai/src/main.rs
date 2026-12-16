use genai::Client;
use genai::chat::{ChatMessage, ChatRequest};

#[tokio::main(flavor = "current_thread")]
async fn main() {
    let client = Client::new().unwrap();
    let req = ChatRequest::new(vec![ChatMessage::user("hello")]);
    if let Ok(resp) = client.exec_chat("gpt-4.1", req, None).await {
        println!("{:?}", resp.first_text());
    }
}
