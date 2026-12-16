import OpenAI from "openai";
import Anthropic from "@anthropic-ai/sdk";
import { GoogleGenAI } from "@google/genai";

export default {
  async fetch(req: Request, env: { OPENAI_API_KEY: string; ANTHROPIC_API_KEY: string; GEMINI_API_KEY: string }): Promise<Response> {
    const p = new URL(req.url).pathname;
    if (p === "/claude") {
      const c = new Anthropic({ apiKey: env.ANTHROPIC_API_KEY });
      const msg = await c.messages.create({ model: "claude-sonnet-4-5-20250929", max_tokens: 1024, messages: [{ role: "user", content: "hello" }] });
      const first = msg.content[0];
      return Response.json({ text: first && first.type === "text" ? first.text : "" });
    }
    if (p === "/gemini") {
      const ai = new GoogleGenAI({ apiKey: env.GEMINI_API_KEY });
      const resp = await ai.models.generateContent({ model: "gemini-2.5-flash", contents: "hello" });
      return Response.json({ text: resp.text ?? "" });
    }
    const c = new OpenAI({ apiKey: env.OPENAI_API_KEY });
    const resp = await c.responses.create({ model: "gpt-4.1", input: "hello" });
    return Response.json({ text: resp.output_text });
  },
};
