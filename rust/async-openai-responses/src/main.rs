use async_openai::{Client, types::responses::CreateResponseArgs};

#[tokio::main(flavor = "current_thread")]
async fn main() {
    let client = Client::new();
    let req = CreateResponseArgs::default()
        .model("gpt-4.1")
        .input("hello")
        .build()
        .unwrap();
    if let Ok(resp) = client.responses().create(req).await {
        println!("{:?}", resp.id);
    }
}
