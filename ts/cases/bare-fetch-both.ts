type OpenAIResponse = {
  output?: Array<{ type?: string; content?: Array<{ type?: string; text?: string }> }>;
};

function extractOutputText(data: OpenAIResponse): string {
  const texts: string[] = [];
  for (const item of data.output ?? []) {
    if (item.type !== "message") continue;
    for (const part of item.content ?? []) {
      if (part.type === "output_text" && typeof part.text === "string") {
        texts.push(part.text);
      }
    }
  }
  return texts.join("");
}

export default {
  async fetch(req: Request, env: { OPENAI_API_KEY: string; ANTHROPIC_API_KEY: string }): Promise<Response> {
    if (new URL(req.url).pathname === "/claude") {
      const res = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "x-api-key": env.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json" },
        body: JSON.stringify({ model: "claude-sonnet-4-5-20250929", max_tokens: 1024, messages: [{ role: "user", content: "hello" }] }),
      });
      if (!res.ok) return new Response("upstream error", { status: res.status });
      const data = (await res.json()) as { content?: Array<{ type?: string; text?: string }> };
      const first = data.content?.[0];
      return Response.json({ text: first && first.type === "text" && typeof first.text === "string" ? first.text : "" });
    }
    const res = await fetch("https://api.openai.com/v1/responses", {
      method: "POST",
      headers: { Authorization: `Bearer ${env.OPENAI_API_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({ model: "gpt-4.1", input: "hello" }),
    });
    if (!res.ok) return new Response("upstream error", { status: res.status });
    const data = (await res.json()) as OpenAIResponse;
    return Response.json({ text: extractOutputText(data) });
  },
};
