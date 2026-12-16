import OpenAI from "openai";
import Anthropic from "@anthropic-ai/sdk";

export default {
  async fetch(req: Request, env: { OPENAI_API_KEY: string; ANTHROPIC_API_KEY: string }): Promise<Response> {
    if (new URL(req.url).pathname === "/claude") {
      const client = new Anthropic({ apiKey: env.ANTHROPIC_API_KEY });
      const msg = await client.messages.create({
        model: "claude-sonnet-4-5-20250929",
        max_tokens: 1024,
        messages: [{ role: "user", content: "hello" }],
      });
      const first = msg.content[0];
      return Response.json({ text: first && first.type === "text" ? first.text : "" });
    }
    const client = new OpenAI({ apiKey: env.OPENAI_API_KEY });
    const resp = await client.responses.create({ model: "gpt-4.1", input: "hello" });
    return Response.json({ text: resp.output_text });
  },
};
