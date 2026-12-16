import { generateText } from "ai";
import { createAnthropic } from "@ai-sdk/anthropic";

export default {
  async fetch(_req: Request, env: { ANTHROPIC_API_KEY: string }): Promise<Response> {
    const anthropic = createAnthropic({ apiKey: env.ANTHROPIC_API_KEY });
    const { text } = await generateText({ model: anthropic("claude-sonnet-4-5-20250929"), prompt: "hello" });
    return Response.json({ text });
  },
};
