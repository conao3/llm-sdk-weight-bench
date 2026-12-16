use serde::Serialize;

#[derive(Serialize)]
struct Req<'a> {
    model: &'a str,
    input: &'a str,
}

#[tokio::main(flavor = "current_thread")]
async fn main() {
    let key = std::env::var("OPENAI_API_KEY").unwrap_or_default();
    let client = reqwest::Client::new();
    let res = client
        .post("https://api.openai.com/v1/responses")
        .bearer_auth(key)
        .json(&Req { model: "gpt-4.1", input: "hello" })
        .send()
        .await;
    if let Ok(r) = res {
        if let Ok(s) = r.text().await {
            println!("{s}");
        }
    }
}
