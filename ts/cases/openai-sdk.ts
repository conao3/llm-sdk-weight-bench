import OpenAI from "openai";

export default {
  async fetch(_req: Request, env: { OPENAI_API_KEY: string }): Promise<Response> {
    const client = new OpenAI({ apiKey: env.OPENAI_API_KEY });
    const resp = await client.responses.create({ model: "gpt-4.1", input: "hello" });
    return Response.json({ text: resp.output_text });
  },
};
