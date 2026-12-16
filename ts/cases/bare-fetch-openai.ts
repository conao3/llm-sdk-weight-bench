type OpenAIResponse = {
  output?: Array<{ type?: string; content?: Array<{ type?: string; text?: string }> }>;
};

export function extractOutputText(data: OpenAIResponse): string {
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
  async fetch(_req: Request, env: { OPENAI_API_KEY: string }): Promise<Response> {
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
