export default {
  async fetch(_req: Request, env: { OPENAI_API_KEY: string }): Promise<Response> {
    const res = await fetch("https://api.openai.com/v1/responses", {
      method: "POST",
      headers: { Authorization: `Bearer ${env.OPENAI_API_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({ model: "gpt-4.1", input: "hello" }),
    });
    if (!res.ok) return new Response("upstream error", { status: res.status });
    const data = (await res.json()) as { output_text?: string };
    return Response.json({ text: data.output_text ?? "" });
  },
};
