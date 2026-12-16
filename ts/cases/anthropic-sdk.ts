import Anthropic from "@anthropic-ai/sdk";

export default {
  async fetch(_req: Request, env: { ANTHROPIC_API_KEY: string }): Promise<Response> {
    const client = new Anthropic({ apiKey: env.ANTHROPIC_API_KEY });
    const msg = await client.messages.create({
      model: "claude-sonnet-4-5-20250929",
      max_tokens: 1024,
      messages: [{ role: "user", content: "hello" }],
    });
    const first = msg.content[0];
    return Response.json({ text: first && first.type === "text" ? first.text : "" });
  },
};
