import { GoogleGenAI } from "@google/genai";

export default {
  async fetch(_req: Request, env: { GEMINI_API_KEY: string }): Promise<Response> {
    const ai = new GoogleGenAI({ apiKey: env.GEMINI_API_KEY });
    const resp = await ai.models.generateContent({ model: "gemini-2.5-flash", contents: "hello" });
    return Response.json({ text: resp.text ?? "" });
  },
};
