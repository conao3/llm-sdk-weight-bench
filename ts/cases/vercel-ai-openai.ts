import { generateText } from "ai";
import { createOpenAI } from "@ai-sdk/openai";

export default {
  async fetch(_req: Request, env: { OPENAI_API_KEY: string }): Promise<Response> {
    const openai = createOpenAI({ apiKey: env.OPENAI_API_KEY });
    const { text } = await generateText({ model: openai("gpt-4.1"), prompt: "hello" });
    return Response.json({ text });
  },
};
