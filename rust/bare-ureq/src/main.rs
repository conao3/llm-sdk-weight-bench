use serde::Serialize;

#[derive(Serialize)]
struct Req<'a> {
    model: &'a str,
    input: &'a str,
}

fn main() {
    let key = std::env::var("OPENAI_API_KEY").unwrap_or_default();
    let res = ureq::post("https://api.openai.com/v1/responses")
        .header("Authorization", &format!("Bearer {key}"))
        .send_json(Req { model: "gpt-4.1", input: "hello" });
    if let Ok(mut r) = res {
        if let Ok(s) = r.body_mut().read_to_string() {
            println!("{s}");
        }
    }
}
