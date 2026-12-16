import { generateText } from "ai";
import { createOpenAI } from "@ai-sdk/openai";
import { createAnthropic } from "@ai-sdk/anthropic";

export default {
  async fetch(req: Request, env: { OPENAI_API_KEY: string; ANTHROPIC_API_KEY: string }): Promise<Response> {
    const model = new URL(req.url).pathname === "/claude"
      ? createAnthropic({ apiKey: env.ANTHROPIC_API_KEY })("claude-sonnet-4-5-20250929")
      : createOpenAI({ apiKey: env.OPENAI_API_KEY })("gpt-4.1");
    const { text } = await generateText({ model, prompt: "hello" });
    return Response.json({ text });
  },
};
