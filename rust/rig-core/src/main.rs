use rig_core::{
    completion::CompletionRequest,
    providers::openai::{self, OpenAI},
};

#[tokio::main(flavor = "current_thread")]
async fn main() {
    if let Ok(client) = OpenAI::from_env() {
        let model = client.completion(openai::GPT_5_2);
        if let Ok(resp) = model.call(CompletionRequest::new("hello")).await {
            println!("{}", resp.text());
        }
    }
}
